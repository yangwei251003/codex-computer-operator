"""Idempotent user routing installation; never edits MCP or credentials."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time

START = '<!-- codex-computer-operator:begin -->'
END = '<!-- codex-computer-operator:end -->'

def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='.operator-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

def deploy(action, home, state, skill):
    override = home / 'AGENTS.override.md'
    target = override if override.exists() else home / 'AGENTS.md'
    manifest = state / 'deployment.json'
    prior = json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else None
    raw = target.read_bytes() if target.exists() else b''
    text = raw.decode('utf-8-sig')
    block = START + '\n## 全局电脑操作员入口\n\n用户真实要求操控电脑、操作软件或浏览器、检查界面、跨软件导入导出，或诊断/续接电脑控制时，先完整读取 `' + str(skill / 'SKILL.md') + '` 并执行能力检查与操作验证流程。技能清单尚未刷新时直接按此路径读取；不要未探测就说无法操作或默认要求重启。Windows 原生入口优先发现 `mcp__node_repl__js` 并使用 `@oai/sky`；浏览器入口失败不等于桌面入口失败。仅解释、写提示词或只写不运行的代码不触发实际操作。此段不扩大用户授权，不覆盖宿主策略和更高优先级规则。\n' + END
    if text.count(START) != text.count(END) or text.count(START) > 1 or (START in text and text.index(END) < text.index(START)):
        raise ValueError('归属标记冲突，保留原文件')
    old = text[text.index(START):text.index(END)+len(END)] if START in text else None
    if action == 'status':
        return {'target': str(target), 'skill': str(skill), 'routed': old == block, 'manifest': bool(prior)}
    if old and old != block and (not prior or old != prior.get('block')):
        raise ValueError('路由块被修改或归属未知，保留用户编辑')
    if prior and prior['target'] != str(target):
        raise ValueError('有效全局文件发生变化，需核对旧路由后再迁移')
    if action == 'uninstall':
        if not old:
            return {'changed': False, 'source_retained': True}
        if not prior or old != prior['block']:
            raise ValueError('没有匹配安装记录，不撤销未知块')
        updated = text.replace(old, '', 1)
    else:
        if old == block:
            disabled = skill / 'SKILL.md.disabled'
            if disabled.exists() and not (skill / 'SKILL.md').exists():
                disabled.rename(skill / 'SKILL.md')
            return {'changed': False, 'target': str(target)}
        updated = text.replace(old, block, 1) if old else text + ('\n' if text.endswith('\n') else '\n\n') + block + '\n'
    state.mkdir(parents=True, exist_ok=True)
    backup = state / ('agents-' + str(time.time_ns()) + '.bak')
    backup.write_bytes(raw)
    # Compare immediately before replace to avoid overwriting ordinary intervening edits.
    if (target.read_bytes() if target.exists() else b'') != raw:
        raise ValueError('检测到并发编辑，未写入')
    atomic(target, updated.encode('utf-8'))
    if action == 'install':
        atomic(manifest, json.dumps({'target': str(target), 'block': block, 'backup': str(backup), 'before_sha256': hashlib.sha256(raw).hexdigest()}, ensure_ascii=False).encode('utf-8'))
        if (skill / 'SKILL.md.disabled').exists() and not (skill / 'SKILL.md').exists():
            (skill / 'SKILL.md.disabled').rename(skill / 'SKILL.md')
    elif (skill / 'SKILL.md').exists():
        # Retain the user's source edits but remove the discovery entrypoint.
        if (skill / 'SKILL.md.disabled').exists():
            raise ValueError('已撤销路由；disabled文件已存在，未覆盖技能文件，需核对后停用')
        (skill / 'SKILL.md').rename(skill / 'SKILL.md.disabled')
    return {'changed': True, 'target': str(target), 'backup': str(backup), 'source_retained': True}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['install', 'status', 'uninstall'])
    parser.add_argument('--home', type=Path, default=Path(os.environ.get('CODEX_HOME', str(Path.home()/'.codex'))))
    parser.add_argument('--state-dir', type=Path, default=Path(os.environ.get('LOCALAPPDATA', str(Path.home()/'.local/share')))/'CodexComputerOperator'/'deployment')
    parser.add_argument('--skill-dir', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        print(json.dumps(deploy(args.action, args.home.resolve(), args.state_dir.resolve(), args.skill_dir.resolve()), ensure_ascii=False))
    except (ValueError, OSError) as error:
        parser.exit(1, str(error)+'\n')
