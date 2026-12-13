const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');

const MARKER = '.visual-companion-workspace.json';
const KINDS = new Set(['scratch', 'work']);

function createSession(kind, configuredRoot, projectDir) {
  if (!KINDS.has(kind)) throw new Error('workspace kind must be scratch or work');
  const root = configuredRoot || process.env.AGENT_WORKSPACE_ROOT || path.join(
    process.env.XDG_DATA_HOME || path.join(os.homedir(), '.local', 'share'),
    'agent-workspaces',
  );
  if (!path.isAbsolute(root)) throw new Error('workspace root must be an absolute path');
  const project = projectDir ? fs.realpathSync(projectDir) : null;
  if (project && !fs.statSync(project).isDirectory()) throw new Error('project must be a directory');
  fs.mkdirSync(root, { recursive: true, mode: 0o700 });
  const canonicalRoot = fs.realpathSync(root);
  const parent = path.join(canonicalRoot, kind);
  fs.mkdirSync(parent, { recursive: true, mode: 0o700 });
  if (fs.realpathSync(parent) !== parent) throw new Error('workspace kind directory must not be a symlink');
  if (process.platform === 'linux') {
    const type = fs.statfsSync(parent).type;
    if (type === 0x01021994 || type === 0x858458f6) {
      throw new Error('workspace storage is memory-backed; configure a disk-backed AGENT_WORKSPACE_ROOT');
    }
  }
  const session = fs.mkdtempSync(path.join(parent, 'visual-companion-'));
  const record = {
    version: 1, owner: 'visual-companion', kind,
    root: canonicalRoot, session, project,
    purpose: 'Visual discussion screens and interaction state',
    created_at: new Date().toISOString(),
  };
  try {
    fs.writeFileSync(path.join(session, MARKER), JSON.stringify(record) + '\n',
      { flag: 'wx', mode: 0o600 });
    fs.mkdirSync(path.join(session, 'content'), { mode: 0o700 });
    fs.mkdirSync(path.join(session, 'state'), { mode: 0o700 });
  } catch (error) {
    // Only this newly allocated, not-yet-published directory is owned here.
    fs.rmSync(session, { recursive: true, force: true });
    throw error;
  }
  return session;
}

function inspectSession(session) {
  if (!path.isAbsolute(session)) throw new Error('session directory must be absolute');
  if (!fs.existsSync(session)) return { missing: true };
  if (fs.lstatSync(session).isSymbolicLink() || fs.realpathSync(session) !== path.resolve(session)) {
    throw new Error('refusing a session path that traverses a symlink');
  }
  const marker = path.join(session, MARKER);
  if (!fs.existsSync(marker)) return { managed: false };
  if (fs.lstatSync(marker).isSymbolicLink()) throw new Error('workspace marker must not be a symlink');
  const record = JSON.parse(fs.readFileSync(marker, 'utf8'));
  if (record.version !== 1 || record.owner !== 'visual-companion' ||
      !KINDS.has(record.kind) || record.session !== path.resolve(session) ||
      typeof record.root !== 'string' || !path.isAbsolute(record.root) ||
      fs.realpathSync(record.root) !== record.root ||
      path.dirname(record.session) !== path.join(record.root, record.kind) ||
      !/^visual-companion-[A-Za-z0-9]+$/.test(path.basename(record.session))) {
    throw new Error('workspace ownership record does not match this directory');
  }
  return { managed: true, ...record };
}

function processState(pid) {
  if (!Number.isSafeInteger(pid) || pid < 1) return 'unknown';
  try {
    process.kill(pid, 0);
  } catch (error) {
    return error.code === 'ESRCH' ? 'stopped' : 'unknown';
  }
  const result = spawnSync('ps', ['-o', 'stat=', '-p', String(pid)], {
    encoding: 'utf8', timeout: 1000, killSignal: 'SIGKILL',
  });
  const state = result.stdout?.trim();
  if (result.error || result.status !== 0 || !state || /\s/.test(state)) {
    // The process may have exited between signal 0 and inspection. Only an OS
    // no-such-process result establishes absence; inspection failure does not.
    try { process.kill(pid, 0); }
    catch (error) { if (error.code === 'ESRCH') return 'stopped'; }
    return 'unknown';
  }
  // An exited child awaiting its parent's wait() no longer uses its files.
  return state.startsWith('Z') ? 'stopped' : 'running';
}

function cleanupSession(session, { removeWork = false, exitingPid = null } = {}) {
  const record = inspectSession(session);
  if (record.missing) return { cleanup: 'absent' };
  if (!record.managed) return { cleanup: 'unmanaged' };
  const pidFile = path.join(session, 'state', 'server.pid');
  if (fs.existsSync(pidFile)) {
    const pid = Number(fs.readFileSync(pidFile, 'utf8').trim());
    if (!Number.isSafeInteger(pid) || pid < 1) throw new Error('invalid server PID; retain workspace for inspection');
    if (pid !== exitingPid) {
      const state = processState(pid);
      if (state === 'unknown') throw new Error('process state unknown; restore process inspection and retry; retain workspace and metadata');
      if (state === 'running') throw new Error('server is still running; stop it before removing its workspace');
    }
  } else if (exitingPid === null && fs.existsSync(path.join(session, 'state', 'server-info'))) {
    throw new Error('PID missing for a possibly running session; retain workspace for inspection');
  }
  if (record.kind === 'work' && !removeWork) {
    return { cleanup: 'retained', workspace_kind: record.kind };
  }
  fs.rmSync(session, { recursive: true });
  return { cleanup: 'removed', workspace_kind: record.kind };
}

if (require.main === module) {
  try {
    const [action, ...args] = process.argv.slice(2);
    if (action === 'create') {
      console.log(createSession(args[0], args[1], args[2]));
    } else if (action === 'inspect') {
      console.log(JSON.stringify(inspectSession(args[0])));
    } else if (action === 'process-state') {
      console.log(processState(Number(args[0])));
    } else if (action === 'cleanup') {
      console.log(JSON.stringify({ status: args[2], ...cleanupSession(args[0], { removeWork: args[1] === 'true' }) }));
    } else {
      throw new Error('unknown workspace operation');
    }
  } catch (error) {
    console.error(JSON.stringify({ error: error.message }));
    process.exitCode = 1;
  }
}

module.exports = { createSession, inspectSession, cleanupSession, processState };
