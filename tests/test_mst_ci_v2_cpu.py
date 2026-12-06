"""Synthetic Linux mount/quota shapes, including actual v2 root semantics."""
from pathlib import Path
import unittest
from scripts.mst_ci_v2_cpu import inspect


class V2CPUtests(unittest.TestCase):
    def inspect(self,files,membership='0::/job/child',mount='42 1 0:28 / /cg rw - cgroup2 cgroup rw'):
        def read(p):
            if str(p) not in files:raise FileNotFoundError(str(p))
            return files[str(p)]
        return inspect(8,membership,mount,reader=read)

    def test_v2_ancestor_quota_and_missing_root_interface(self):
        e=self.inspect({'/cg/job/child/cpu.max':'max 100000','/cg/job/cpu.max':'250000 100000','/cg/cgroup.controllers':'cpu io memory'})
        self.assertEqual(e['capacity'],2);self.assertEqual(e['reason'],'EXACT_VISIBLE_CPU_LIMITS')

    def test_v2_namespace_root_with_quota(self):
        e=self.inspect({'/cg/cpu.max':'150000 100000'},membership='0::/')
        self.assertEqual(e['capacity'],1)

    def test_v1_cpu_controller(self):
        e=self.inspect({'/cg/job/cpu.cfs_quota_us':'400000','/cg/job/cpu.cfs_period_us':'100000','/cg/cpu.cfs_quota_us':'-1','/cg/cpu.cfs_period_us':'100000'},membership='2:cpu,cpuacct:/job',mount='42 1 0:28 / /cg rw - cgroup cgroup rw,cpu,cpuacct')
        self.assertEqual(e['capacity'],4)

    def test_hidden_mount_and_unreadable_fail_closed(self):
        self.assertIsNone(self.inspect({},mount='42 1 0:28 /host /cg rw - cgroup2 cgroup rw')['capacity'])
        self.assertIsNone(self.inspect({'/cg/job/cgroup.subtree_control':'cpu','/cg/job/cpu.max':'max 100000'})['capacity'])
        self.assertIsNone(self.inspect({'/cg/job/child/cpu.max':'broken'})['capacity'])

    def test_undelegated_child_keeps_ancestor_constraint(self):
        e=self.inspect({'/cg/job/cgroup.subtree_control':'memory','/cg/job/cpu.max':'300000 100000','/cg/cgroup.controllers':'cpu memory'})
        self.assertEqual(e['capacity'],3)
