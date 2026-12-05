"""Conservative Linux runner CPU evidence; no assumed quota on unknown mounts."""
from pathlib import Path
import os


def inspect(affinity, membership, mountinfo, *, reader=lambda p: p.read_text()):
    result = {'affinity':affinity,'capacity':None,'controller':None,'quotas':[],'reason':'UNKNOWN'}
    if type(affinity) is not int or affinity <= 0:
        result['reason']='AFFINITY_UNAVAILABLE';return result
    try:
        groups=[line.split(':',2) for line in membership.splitlines() if line]
        v1=[row[2] for row in groups if 'cpu' in row[1].split(',')]
        v2=[row[2] for row in groups if row[0]=='0' and row[1]=='']
        version='v1' if v1 else 'v2';selected=v1 if v1 else v2
        result['controller']=version
        if len(selected)!=1:
            result['reason']='CPU_MEMBERSHIP_UNAVAILABLE';return result
        mounts=[]
        for line in mountinfo.splitlines():
            left,right=line.split(' - ',1);a,b=left.split(),right.split()
            if (version=='v2' and b[0]=='cgroup2') or (version=='v1' and b[0]=='cgroup' and 'cpu' in b[2].split(',')):
                mounts.append((a[3],a[4]))
        # A subtree mount may hide inherited CPU limits. Never infer unlimited.
        if len(mounts)!=1 or mounts[0][0]!='/':
            result['reason']='CPU_ANCESTORS_NOT_FULLY_VISIBLE';return result
        mount=Path(mounts[0][1]);group=mount/selected[0].lstrip('/')
        if not mount.is_absolute() or not selected[0].startswith('/') or '..' in group.parts or '\\' in str(group) or not group.is_relative_to(mount):
            result['reason']='CPU_PATH_UNSUPPORTED';return result
        cap=affinity
        for path in (group,*group.parents):
            if not path.is_relative_to(mount):
                break
            try:
                if version=='v2':
                    quota,period=reader(path/'cpu.max').split()
                else:
                    quota=reader(path/'cpu.cfs_quota_us').strip();period=reader(path/'cpu.cfs_period_us').strip()
            except FileNotFoundError:
                if version=='v2' and path==mount:
                    # cgroup v2 cpu.max is a non-root interface; verify root exists.
                    reader(path/'cgroup.controllers')
                    result['quotas'].append({'path':str(path),'quota':'root_no_limit','period':None})
                    break
                if version=='v2' and 'cpu' not in reader(path.parent/'cgroup.subtree_control').split():
                    # CPU controller is not delegated at this edge; ancestors still checked.
                    result['quotas'].append({'path':str(path),'quota':'not_delegated','period':None})
                    continue
                raise
            p=int(period)
            if p<=0:
                raise ValueError('period')
            q=None if (version=='v2' and quota=='max') or (version=='v1' and quota=='-1') else int(quota)
            if q is not None:
                if q<=0:
                    raise ValueError('quota')
                cap=min(cap,q//p)
            result['quotas'].append({'path':str(path),'quota':q,'period':p})
            if path==mount:
                break
        result.update(capacity=cap,reason='EXACT_VISIBLE_CPU_LIMITS')
    except (OSError,ValueError,IndexError,TypeError):
        result['reason']='CPU_LIMIT_UNREADABLE'
    return result


def evidence():
    try:
        return inspect(len(os.sched_getaffinity(0)),Path('/proc/self/cgroup').read_text(),Path('/proc/self/mountinfo').read_text())
    except (AttributeError,OSError):
        return {'affinity':None,'capacity':None,'controller':None,'quotas':[],'reason':'CPU_EVIDENCE_UNAVAILABLE'}
