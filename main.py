#!/usr/bin/env python
# -*- coding: utf-8 -*-6
"""
ABAQUS Agent 主程序

基于DeepSeek大模型的ABAQUS仿真智能助手
33
使用方法:
    python main.py                    # 交互模式（默认执行ABAQUS）
    python main.py --no-execute       # 交互模式（仅生成脚本）
    python main.py --template beam    # 使用梁模板
    python main.py -i "创建一个简支梁" # 自然语言输入
"""

import argparse
import sys
import json
from pathlib import Path

# 添加项目路径6
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agent.agent import AbaqusAgent, interactive_mode
from agent.planner import Planner
from templates.template_generator import (
    generate_beam_model,
    generate_plate_model,
    generate_cylindrical_shell_model
)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='ABAQUS Agent - 智能仿真助手')
    parser.add_argument('--api-key', type=str, help='DeepSeek API密钥')
    parser.add_argument('--case', type=str, help='案例名称')
    parser.add_argument('--input', '-i', type=str, help='用户输入需求')
    parser.add_argument('--template', '-t', choices=['beam', 'plate', 'shell'],
                        help='使用预设模板')
    parser.add_argument('--interactive', '-I', action='store_true',
                        help='交互模式')
    parser.add_argument('--no-execute', action='store_true',
                        help='不执行ABAQUS命令（默认会执行）')
    parser.add_argument('--stages', action='store_true',
                        help='分阶段生成脚本（每个模块一个.py文件）')

    args = parser.parse_args()

    # 默认执行ABAQUS，除非指定 --no-execute
    execute_abaqus = not args.no_execute

    # 初始化Agent
    agent = AbaqusAgent(api_key=args.api_key)

    # 交互模式（默认）
    if args.interactive or (not args.input and not args.template):
        interactive_mode(agent, execute_abaqus=execute_abaqus)
        return

    # 使用模板
    if args.template:
        case_name = args.case or f"template_{args.template}"
        agent.create_case(case_name)

        print(f"使用模板: {args.template}")

        # 生成脚本
        working_dir = str(agent.workspace / case_name)

        if args.template == 'beam':
            code = generate_beam_model(
                model_name='BeamModel',
                length=10.0,
                width=0.2,
                height=0.4,
                load=10000.0,
                working_dir=working_dir
            )
        elif args.template == 'plate':
            code = generate_plate_model(
                model_name='PlateModel',
                length=2.0,
                width=1.0,
                thickness=0.01,
                pressure=1000.0,
                working_dir=working_dir
            )
        elif args.template == 'shell':
            code = generate_cylindrical_shell_model(
                model_name='CylindricalShellModel',
                radius=1.0,
                length=2.0,
                thickness=0.01,
                pressure=1000.0,
                working_dir=working_dir
            )

        # 保存脚本
        script_path = agent.workspace / case_name / "abq_model.py"
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(code)

        print("模板脚本已保存: " + str(script_path))

        # 执行ABAQUS
        if execute_abaqus:
            print("\n正在执行ABAQUS...")
            agent.build_model(case_name)
        else:
            print("\n跳过ABAQUS执行（仅生成脚本）")
        return

    # 运行完整工作流
    if args.input:
        # 使用--stages参数分阶段生成脚本
        if args.stages:
            # 1. 创建case
            agent.create_case(args.case)
            
            # 2. 解析任务
            planner = Planner(api_key=args.api_key)
            task_plan = planner.analyze_requirement(args.input)
            
            # 3. 保存demand.json
            demand_path = agent.workspace / "demand.json"
            with open(demand_path, 'w', encoding='utf-8') as f:
                json.dump(task_plan, f, ensure_ascii=False, indent=2)
            print("需求文件已保存: " + str(demand_path))
            
            # 4. 从文件读取task_plan（确保使用保存的数据）
            with open(demand_path, 'r', encoding='utf-8') as f:
                task_plan = json.load(f)
            
            # 5. 生成分阶段脚本
            results = agent.build_model_stages(task_plan, execute_scripts=execute_abaqus)
            
            print("\n" + "=" * 50)
            print("All stage scripts generated!")
            print("Scripts saved in: " + str(agent.workspace))
            print("CAE file: " + results.get("cae_file", "N/A"))
            print("=" * 50)
            
            print("\nGenerated scripts:")
            for module, script_path in results.get("scripts", {}).items():
                print("  - " + module + ": " + Path(script_path).name)
            
            return
        
        # 默认工作流程
        agent.run_full_workflow(args.input, args.case, execute_abaqus=execute_abaqus)


# 直接运行（支持F5）
if __name__ == "__main__":
    main()
