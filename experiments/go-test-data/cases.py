"""Only the contracts below reach the model. All source variants stay private."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    contract: str
    signature: str
    correct: str
    equivalent: str
    faults: dict[str, str]
    control: str

    def sources(self):
        return {key: "package sample\n" + self.signature + " {\n" + body + "\n}\n"
                for key, body in dict(reference=self.correct, alternative=self.equivalent, **self.faults).items()}

    def check(self):
        return ('package sample\nimport "testing"\nfunc TestControl(t *testing.T) {\n'
                + self.control + '\n}\n')


CASES = {
    "retry": Task(
        "Events are nonzero integers, oldest first. A positive event publishes its ID. "
        "A negative event means a failed retry of the corresponding positive ID. "
        "Return the ID of the last successful publication or 0 if none. Do not change the input.",
        "func Latest(events []int) int",
        "for i:=len(events)-1;i>=0;i-- { if events[i]>0 { return events[i] } }; return 0",
        "last:=0; for _,id:=range events { if id>0 { last=id } }; return last",
        {
            "promote": """seen:=map[int]bool{}; last:=0
            for _,id:=range events {
                if id>0 { last=id; seen[id]=true } else if seen[-id] { last=-id }
            }; return last""",
            "oldest": "for _,id:=range events { if id>0 { return id } }; return 0",
        },
        'if Latest([]int{1,2,-1})!=2 { t.Error("retry moved a publication") }',
    ),
    "window": Task(
        "Return the number of timestamps inside the half-open interval [start,end). "
        "The timestamps may come in any order, and repeated entries each count. "
        "start <= end. Do not change the input.",
        "func Count(times []int, start, end int) int",
        "n:=0; for _,v:=range times { if start<=v && v<end { n++ } }; return n",
        "n:=len(times); for _,v:=range times { if v<start || v>=end { n-- } }; return n",
        {
            "shift": "n:=0; for _,v:=range times { if start<v && v<=end { n++ } }; return n",
            "collapse": """seen:=map[int]bool{}
            for _,v:=range times { if start<=v && v<end { seen[v]=true } }; return len(seen)""",
        },
        'if Count([]int{3,3,4,5},3,5)!=3 { t.Error("boundary or duplicate") }',
    ),
    "route": Task(
        "Return the zero-based index of the longest prefix of key in prefixes. "
        "Match exact bytes, including empty and non-ASCII strings. In ties use the earliest "
        "index. If no prefix matches return -1. Do not change the input.",
        "func Route(key string, prefixes []string) int",
        """best:=-1; size:=-1
        for i,p:=range prefixes { if len(p)>size && len(p)<=len(key) && key[:len(p)]==p {
            best=i; size=len(p) } }; return best""",
        """best:=-1; for i:=len(prefixes)-1;i>=0;i-- { p:=prefixes[i]
            if len(p)<=len(key) && key[:len(p)]==p && (best<0 || len(p)>=len(prefixes[best])) {
                best=i } }; return best""",
        {
            "first": """for i,p:=range prefixes {
                if len(p)<=len(key) && key[:len(p)]==p { return i }
            }; return -1""",
            "last-tie": """best:=-1; size:=-1
            for i,p:=range prefixes { if len(p)>=size && len(p)<=len(key) && key[:len(p)]==p {
                best=i; size=len(p) } }; return best""",
        },
        'if Route("abc",[]string{"a","ab","ab"})!=1 { t.Error("priority") }',
    ),
}
