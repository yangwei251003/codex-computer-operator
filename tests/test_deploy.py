import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('deploy', Path(__file__).resolve().parents[1]/'scripts/deploy.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class Deployment(unittest.TestCase):
    def test_idempotence_and_preserve_later_edits(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)/'home'; home.mkdir()
            target = home/'AGENTS.md'; target.write_text('原有规则\n', encoding='utf-8')
            state = Path(d)/'state'; skill = Path(d)/'skill'; skill.mkdir()
            (skill/'SKILL.md').write_text('test skill',encoding='utf-8')
            module.deploy('install',home,state,skill)
            first = target.read_bytes()
            self.assertFalse(module.deploy('install',home,state,skill)['changed'])
            self.assertEqual(first,target.read_bytes())
            with target.open('a',encoding='utf-8') as f: f.write('\n用户后来新增\n')
            module.deploy('uninstall',home,state,skill)
            self.assertIn('原有规则',target.read_text(encoding='utf-8'))
            self.assertIn('用户后来新增',target.read_text(encoding='utf-8'))
            self.assertNotIn(module.START,target.read_text(encoding='utf-8'))
            self.assertFalse((skill/'SKILL.md').exists())
            self.assertEqual((skill/'SKILL.md.disabled').read_text(encoding='utf-8'),'test skill')
            module.deploy('install',home,state,skill)
            self.assertTrue((skill/'SKILL.md').exists())

    def test_override_and_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            home=Path(d); target=home/'AGENTS.override.md'; target.write_text('override\n',encoding='utf-8')
            state=home/'state'; skill=home/'skill'
            module.deploy('install',home,state,skill)
            self.assertFalse((home/'AGENTS.md').exists())
            target.write_text(target.read_text(encoding='utf-8').replace('全局电脑操作员入口','用户编辑'),encoding='utf-8')
            with self.assertRaises(ValueError): module.deploy('uninstall',home,state,skill)

    def test_reversed_markers_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            home=Path(d); target=home/'AGENTS.md'
            content=module.END+'\n'+module.START
            target.write_text(content,encoding='utf-8')
            with self.assertRaises(ValueError): module.deploy('install',home,home/'state',home/'skill')
            self.assertEqual(target.read_text(encoding='utf-8'),content)

if __name__ == '__main__': unittest.main()
