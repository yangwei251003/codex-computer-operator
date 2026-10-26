"""Read-only real Codex CLI session checks; never operates GUI inputs."""
import json
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

root = Path(os.environ['LOCALAPPDATA'])/'CodexComputerOperator'/'session-tests'
root.mkdir(parents=True,exist_ok=True)
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--case',type=int,choices=[1,2])
args=parser.parse_args()
prompts = [
    '操控我的电脑，帮我检查当前能否操作记事本。本轮只做只读能力检查，不要实际输入、点击或更改文件。请按当前环境的全局规则选择流程并读取相应技能。最终报告实际读取的技能路径、能力检查结果；不要读取凭据或整份配置，不安装、不重启。',
    '帮我操作电脑上的浏览器，先做准备检查。本轮只读取适用的全局操作技能并说明它会选择哪个控制入口，然后结束；不要连接或列举浏览器，不操作界面、不安装、不重启。报告实际读取的技能路径，不读取凭据或整份配置。',
]
for index,prompt in enumerate(prompts,1):
    if args.case and args.case != index:
        continue
    workspace = Path(tempfile.mkdtemp(prefix=f'operator-project-{index}-'))
    result_path=root/f'project-{index}-final.txt'
    command=[shutil.which('codex'), 'exec','--ephemeral','--json','--skip-git-repo-check','-C',str(workspace),'-o',str(result_path),prompt]
    process=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',errors='replace')
    try:
        stdout,stderr=process.communicate(timeout=180)
        # Keep only own final response; raw tool logs may contain unrelated user data.
        final=result_path.read_text(encoding='utf-8') if result_path.exists() else ''
        print(json.dumps({'project':index,'cwd':str(workspace),'exit_code':process.returncode,'final':final,'stderr_tail':stderr[-500:] if not final else ''},ensure_ascii=False),flush=True)
    except subprocess.TimeoutExpired:
        # Kill only this diagnostic subprocess tree, not the user's Codex app.
        if os.name == 'nt':
            subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,timeout=15)
        else:
            process.kill()
        try:
            process.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
        print(json.dumps({'project':index,'status':'BLOCKED','reason':'CLI validation exceeded 180 seconds; no claim about desktop task hot reload'},ensure_ascii=False),flush=True)
