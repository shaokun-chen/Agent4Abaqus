#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ABAQUS Agent 主类

基于DeepSeek大模型的ABAQUS仿真智能助手
"""

import os
import sys
import json
import time
from pathlib import Path
from typing import Optional, Dict, Any, List

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from utils.config import config
from agent.planner import Planner
from agent.code_generator import CodeGenerator
from agent.executor import Executor
from templates.template_generator import (
    generate_beam_model,
    generate_plate_model,
    generate_cylindrical_shell_model
)


class AbaqusAgent:
    """ABAQUS Agent主类"""

    def __init__(self, api_key: Optional[str] = None):
        """
        初始化ABAQUS Agent

        Args:
            api_key: DeepSeek API密钥，如果为None则从配置文件获取
        """
        self.api_key = api_key or config.get_api_key()

        # 工作目录
        self.workspace = project_root / config.get_working_dir()
        
        # 初始化各模块
        self.planner = Planner(api_key=self.api_key)
        self.code_generator = CodeGenerator(api_key=self.api_key, workspace=str(self.workspace))
        self.executor = Executor()

        self.current_case: Optional[str] = None
        self.case_counter: int = 1

    def create_case(self, case_name: str = None) -> Path:
        """
        创建新的案例目录

        Args:
            case_name: 案例名称（可选，默认自动生成）

        Returns:
            案例目录路径
        """
        if case_name is None:
            self.case_counter += 1
            case_name = "case" + str(self.case_counter)
        
        case_dir = self.workspace
        case_dir.mkdir(parents=True, exist_ok=True)
        self.current_case = case_name
        print("Created case directory: " + str(case_dir))
        return case_dir

    def plan_task(self, user_input: str) -> dict:
        """
        规划任务

        Args:
            user_input: 用户输入的需求描述

        Returns:
            任务规划结果
        """
        print("\n" + "=" * 50)
        print("正在分析需求...")
        print("=" * 50)

        plan = self.planner.analyze_requirement(user_input)
        
        demand_path = self.workspace / "demand.json"
        with open(demand_path, 'w', encoding='utf-8') as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)
        print("需求文件已保存: " + str(demand_path))
        
        with open(demand_path, 'r', encoding='utf-8') as f:
            saved_plan = json.load(f)
        print("\n=== Saved Demand.json ===")
        print(json.dumps(saved_plan, indent=2, ensure_ascii=False))
        print("==========================\n")
        
        use_skill = self.planner.generate_use_skill(plan)
        use_skill_path = self.workspace / "use_skill.json"
        with open(use_skill_path, 'w', encoding='utf-8') as f:
            json.dump(use_skill, f, ensure_ascii=False, indent=2)
        print("Skill文件索引已保存: " + str(use_skill_path))
        
        return plan

    def confirm_plan(self, plan: dict) -> tuple[bool, dict]:
        """
        显示规划摘要并等待用户确认

        Args:
            plan: 任务规划

        Returns:
            (是否确认, 修改后的plan)
        """
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        
        print("\n请确认以上仿真参数是否正确?")
        print("  输入 'y' 或 'yes' 确认并继续")
        print("  输入修改意见来调整参数")
        print("  输入 'q' 或 'quit' 取消本次操作")
        print("  您也可以直接修改 demand.json 文件后按 y 确认")
        
        user_response = input("\n> ").strip()
        
        if user_response.lower() in ['y', 'yes', '是']:
            demand_path = self.workspace / "demand.json"
            with open(demand_path, 'r', encoding='utf-8') as f:
                updated_plan = json.load(f)
            return True, updated_plan
        elif user_response.lower() in ['q', 'quit', '取消', '退出']:
            return False, {}
        else:
            return False, user_response

    def confirm_plan_with_refine(self, task_plan: dict) -> tuple[bool, dict]:
        """
        确认计划并支持多轮调整

        Args:
            task_plan: 初始任务计划

        Returns:
            (是否确认, 最终的task_plan)
        """
        max_adjustments = 3
        adjustment_count = 0
        
        while True:
            print(json.dumps(task_plan, indent=2, ensure_ascii=False))
            
            print("\n请确认以上仿真参数是否正确?")
            print("  输入 'y' 或 'yes' 确认并继续")
            print("  输入修改意见来调整参数")
            print("  输入 'q' 或 'quit' 取消本次操作")
            print("  您也可以直接修改 demand.json 文件后按 y 确认")
            
            user_response = input("\n> ").strip()
            
            if user_response.lower() in ['y', 'yes', '是']:
                demand_path = self.workspace / "demand.json"
                with open(demand_path, 'r', encoding='utf-8') as f:
                    updated_plan = json.load(f)
                return True, updated_plan
            
            elif user_response.lower() in ['q', 'quit', '取消', '退出']:
                return False, {}
            
            elif adjustment_count >= max_adjustments:
                print("\n已达到最大调整次数(" + str(max_adjustments) + "次)，请确认是否继续?")
                print("  输入 'y' 确认当前参数")
                print("  输入其他内容取消")
                final_response = input("> ").strip()
                if final_response.lower() in ['y', 'yes', '是']:
                    demand_path = self.workspace / "demand.json"
                    with open(demand_path, 'r', encoding='utf-8') as f:
                        updated_plan = json.load(f)
                    return True, updated_plan
                else:
                    return False, {}
            
            else:
                print("\n正在根据您的反馈调整参数...")
                task_plan = self.planner.refine_plan(task_plan, user_response)
                
                demand_path = self.workspace / "demand.json"
                with open(demand_path, 'w', encoding='utf-8') as f:
                    json.dump(task_plan, f, ensure_ascii=False, indent=2)
                print("需求文件已更新: " + str(demand_path))
                
                with open(demand_path, 'r', encoding='utf-8') as f:
                    updated_demand = json.load(f)
                print("\n=== Updated Demand.json ===")
                print(json.dumps(updated_demand, indent=2, ensure_ascii=False))
                print("===========================\n")
                
                adjustment_count += 1
                print("\n已进行 " + str(adjustment_count) + " 轮参数调整")

    def generate_code(self, task_plan: dict, case_name: Optional[str] = None) -> str:
        """
        生成ABAQUS Python脚本

        Args:
            task_plan: 任务规划（按模块分组的JSON格式）
            case_name: 案例名称

        Returns:
            生成的Python代码
        """
        if case_name:
            self.current_case = case_name

        if not self.current_case:
            self.current_case = "case" + str(self.case_counter)
            self.case_counter += 1

        case_dir = self.workspace
        case_dir.mkdir(parents=True, exist_ok=True)
        working_dir = str(case_dir)
        
        model_name = task_plan.get("model_name", self.current_case)

        print("\n" + "=" * 50)
        print("正在生成ABAQUS Python脚本...")
        print("=" * 50)

        code = self.code_generator.generate_model_script(task_plan, working_dir)

        script_path = case_dir / "abq_model.py"
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(code)

        print("脚本已保存: " + str(script_path))
        return code

    def build_model(self, case_name: Optional[str] = None, task_plan: Optional[Dict[str, Any]] = None, max_retries: Optional[int] = None) -> dict:
        """
        构建模型

        Args:
            case_name: 案例名称
            task_plan: 任务计划（用于重试时重新生成脚本）
            max_retries: 最大重试次数（默认从配置读取）

        Returns:
            执行结果
        """
        if case_name:
            self.current_case = case_name

        if not self.current_case:
            self.current_case = "case" + str(self.case_counter)
            self.case_counter += 1

        case_dir = self.workspace
        script_path = case_dir / "abq_model.py"

        if not script_path.exists():
            raise FileNotFoundError("Script file not found: " + str(script_path))

        # 从配置读取最大重试次数
        if max_retries is None:
            max_retries = config.get_max_retries()

        retry_count = 0
        last_error = None
        previous_script = None
        
        while retry_count <= max_retries:
            if retry_count > 0:
                print("\nRetry " + str(retry_count) + "/" + str(max_retries))
                if last_error:
                    print("Previous error: " + last_error[:200])
                
                if task_plan:
                    print("Regenerating script with error context...")
                    code = self.code_generator.generate_model_script(
                        task_plan, str(case_dir), 
                        previous_error=last_error,
                        previous_script=previous_script
                    )
                    with open(script_path, 'w', encoding='utf-8') as f:
                        f.write(code)
                    print("Script regenerated: " + str(script_path))
            
            with open(script_path, 'r', encoding='utf-8') as f:
                previous_script = f.read()

            result = self.executor.run_cae_script(str(script_path), working_dir=str(case_dir))
            
            time.sleep(1)
            
            rec_check = self.executor.check_rec_file_error(str(case_dir))
            rpy_check = self.executor.check_rpy_file_error(str(case_dir))
            dat_check = self.executor.check_dat_file_error(str(case_dir))
            
            all_success = result.get('success') and rec_check.get('success') and rpy_check.get('success') and dat_check.get('success')
            
            if all_success:
                model_name = self.current_case
                if task_plan:
                    model_name = task_plan.get("model_name", self.current_case)
                
                cae_file = case_dir / (model_name + ".cae")
                inp_file = case_dir / (model_name + ".inp")
                
                time.sleep(1)
                
                files_status = {
                    "cae_exists": cae_file.exists(),
                    "inp_exists": inp_file.exists()
                }
                
                if files_status["cae_exists"]:
                    print("CAE文件已保存到: " + str(cae_file))
                else:
                    print("警告: CAE文件未生成: " + str(cae_file))
                
                if files_status["inp_exists"]:
                    print("INP文件已保存到: " + str(inp_file))
                else:
                    print("提示: INP文件未生成（可能需要在脚本中显式调用 writeInput）")
                
                print("模型构建成功!")
                result["retries"] = retry_count
                result["files"] = files_status
                result["cae_file"] = str(cae_file) if files_status["cae_exists"] else None
                result["inp_file"] = str(inp_file) if files_status["inp_exists"] else None
                return result
            else:
                error_parts = []
                if not result.get('success'):
                    error_parts.append(result.get('error', result.get('stderr', 'Unknown execution error')))
                if not rec_check.get('success'):
                    error_parts.append("REC file error: " + rec_check.get("error_summary", "Unknown REC error"))
                if not rpy_check.get('success'):
                    error_parts.append("RPY file error: " + rpy_check.get("error_summary", "Unknown RPY error"))
                if not dat_check.get('success'):
                    error_parts.append("DAT file error: " + dat_check.get("error_summary", "Unknown DAT error"))
                
                last_error = "\n".join(error_parts)
                print("Model building failed: " + last_error[:200])
                
                if retry_count >= max_retries:
                    print("Max retries reached")
                    return {
                        "success": False,
                        "error": last_error,
                        "retries": retry_count
                    }
                
                retry_count += 1
        
        return result

    def run_analysis(self, job_name: Optional[str] = None, case_name: Optional[str] = None, task_plan: Optional[Dict[str, Any]] = None, max_retries: Optional[int] = None) -> dict:
        """
        运行分析

        Args:
            job_name: 作业名称
            case_name: 案例名称
            task_plan: 任务计划（用于重试时重新生成脚本）
            max_retries: 最大重试次数（默认从配置读取）

        Returns:
            执行结果
        """
        if case_name:
            self.current_case = case_name

        if not self.current_case:
            self.current_case = "case" + str(self.case_counter)
            self.case_counter += 1

        if not job_name:
            job_name = "Job-" + self.current_case

        if max_retries is None:
            max_retries = config.get_max_retries()

        print("\n" + "=" * 50)
        print("Running analysis job: " + job_name)
        print("=" * 50)

        case_dir = self.workspace
        model_name = self.current_case
        if task_plan:
            model_name = task_plan.get("model_name", self.current_case)

        retry_count = 0
        last_error = None
        
        while retry_count <= max_retries:
            if retry_count > 0:
                print("\nRetry " + str(retry_count) + "/" + str(max_retries))
                if last_error:
                    print("Previous error: " + last_error[:500])
            
            job_script = self.code_generator.generate_job_script(model_name, job_name)
            job_script_path = case_dir / "abq_submit_job.py"

            with open(job_script_path, 'w', encoding='utf-8') as f:
                f.write(job_script)

            result = self.executor.run_job(job_name, str(case_dir))

            dat_file = case_dir / (job_name + ".dat")
            msg_file = case_dir / (job_name + ".msg")
            sta_file = case_dir / (job_name + ".sta")
            
            job_success = result.get('success', False)
            solver_errors = self._check_solver_errors(dat_file, msg_file, str(case_dir))
            
            print(f"[run_analysis] job_success={job_success}, solver_errors_count={len(solver_errors) if solver_errors else 0}")
            
            if job_success and not solver_errors:
                print("Job " + job_name + " completed successfully!")
                result["job_name"] = job_name
                result["retries"] = retry_count
                return result
            
            error_parts = []
            if not job_success:
                error_parts.append("Job execution failed")
                if result.get('error'):
                    error_parts.append(result.get('error'))
                if result.get('stderr'):
                    error_parts.append("STDERR: " + result.get('stderr'))
            
            if solver_errors:
                error_parts.append("Solver Errors found in .dat/.msg file")
                error_parts.extend(solver_errors[:10])
            
            last_error = "\n".join(error_parts)
            print(f"[run_analysis] last_error: {last_error[:300]}")
            print("Analysis failed: " + last_error[:500])
            
            if retry_count >= max_retries:
                print("Max retries reached")
                return {
                    "success": False,
                    "error": last_error,
                    "retries": retry_count
                }
            
            retry_count += 1
            print(f"[run_analysis] retry_count={retry_count}, max_retries={max_retries}")
            
            if task_plan:
                print("Generating fix script...")
                print(f"[run_analysis] task_plan exists: {task_plan is not None}")
                fix_script = self._generate_fix_script(
                    task_plan, 
                    last_error, 
                    str(case_dir),
                    model_name
                )
                
                fix_script_path = case_dir / "abq_modify.py"
                with open(fix_script_path, 'w', encoding='utf-8') as f:
                    f.write(fix_script)
                print("Fix script saved: " + str(fix_script_path))
                
                demand_path = case_dir / "demand.json"
                if demand_path.exists():
                    with open(demand_path, 'r', encoding='utf-8') as f:
                        updated_demand = json.load(f)
                    print("\n=== Updated Demand.json ===")
                    print(json.dumps(updated_demand, indent=2, ensure_ascii=False))
                    print("===========================\n")
                
                print("Running fix script...")
                fix_result = self.executor.run_cae_script(
                    str(fix_script_path), 
                    working_dir=str(case_dir)
                )
                
                if not fix_result.get('success'):
                    print("Fix script execution failed: " + str(fix_result.get('error', ''))[:200])
                    continue
                
                print("Fix script executed, re-running job...")
                result = self.executor.run_job(job_name, str(case_dir))
                
                dat_file = case_dir / (job_name + ".dat")
                msg_file = case_dir / (job_name + ".msg")
                sta_file = case_dir / (job_name + ".sta")
                
                job_success = result.get('success', False)
                solver_errors = self._check_solver_errors(dat_file, msg_file, str(case_dir))
                
                if job_success and not solver_errors:
                    print("Job " + job_name + " completed successfully after fix!")
                    result["job_name"] = job_name
                    result["retries"] = retry_count
                    return result
        
        return {"success": False, "error": last_error, "retries": retry_count}

    def _check_solver_errors(self, dat_file: Path, msg_file: Path, working_dir: str = None) -> List[str]:
        """检查求解器错误
        
        Args:
            dat_file: .dat 文件路径
            msg_file: .msg 文件路径
            working_dir: 工作目录（可选，用于调用executor的check_dat_file_error）
            
        Returns:
            错误列表
        """
        errors = []
        error_keywords = ["ERROR", "FATAL", "INVALID", "WARNING"]
        
        dat_check = None
        if working_dir:
            dat_check = self.executor.check_dat_file_error(str(working_dir))
            if not dat_check.get('success'):
                error_content = dat_check.get('error_content', '')
                errors.append(f"DAT FILE ERROR (line 61+):\n{error_content}")
        
        for file_path in [dat_file, msg_file]:
            if not file_path.exists():
                continue
            
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                for line in content.split('\n'):
                    line_upper = line.upper()
                    if any(kw in line_upper for kw in error_keywords):
                        if len(line.strip()) > 10:
                            errors.append(line.strip())
            except Exception:
                pass
        
        return errors

    def _generate_fix_script(self, task_plan: Dict[str, Any], error: str, working_dir: str, model_name: str) -> str:
        """生成修复脚本
        
        Args:
            task_plan: 任务计划
            error: 错误信息
            working_dir: 工作目录
            model_name: 模型名称
            
        Returns:
            修复脚本内容
        """
        from agent.code_generator import get_required_modules
        
        modules = get_required_modules(task_plan)
        detected_stage = self.code_generator._detect_error_stage(error)
        
        skills_content = ""
        if detected_stage:
            skills_content = self.code_generator._load_stage_skills(detected_stage)
        
        if not skills_content:
            skills_content = self.code_generator._load_skills()
        
        common_errors = self.code_generator.search_common_errors(error)
        
        cae_file = Path(working_dir) / (model_name + ".cae")
        
        prompt = f"""
You need to fix an ABAQUS analysis error. 

## Task Plan (JSON)
{json.dumps(task_plan, indent=2, ensure_ascii=False)}

## Error Message
```
{error}
```

## CAE File
{cae_file.name}

## Problem Analysis
The analysis failed with the above error. You need to:
1. Analyze the error message
2. Modify the existing model to fix the error
3. Generate an ABAQUS Python script (abq_modify.py) that:
   - Opens the existing CAE file: mdb.openAbaqus('{cae_file.name}')
   - Loads the model: mdb.models['{model_name}']
   - Makes the necessary corrections to fix the error
   - Saves the CAE file

## Skills Reference
{skills_content}

## Common Error Solutions (Reference)
{common_errors}

## Important
- This is a MODIFY script, NOT a new model creation
- Use mdb.openAbaqus() to open existing CAE
- Only modify the problematic parts
- After modification, save with: mdb.saveAs('{model_name}')
- Output ONLY the Python code, no explanations
"""
        
        response = self.code_generator.client.chat.completions.create(
            model=self.code_generator.model,
            messages=[
                {"role": "system", "content": "You are an ABAQUS Python scripting expert."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=4000
        )
        
        return response.choices[0].message.content

    def read_results(self, job_name: Optional[str] = None, case_name: Optional[str] = None) -> dict:
        """
        读取分析结果

        Args:
            job_name: 作业名称
            case_name: 案例名称

        Returns:
            结果摘要
        """
        if case_name:
            self.current_case = case_name

        if not self.current_case:
            self.current_case = "case" + str(self.case_counter)
            self.case_counter += 1

        print("\n" + "=" * 50)
        print("Reading analysis results...")
        print("=" * 50)

        case_dir = self.workspace
        if not job_name:
            job_name = "Job-" + self.current_case
        
        odb_file = case_dir / (job_name + ".odb")
        
        if not odb_file.exists():
            odb_files = list(case_dir.glob("*.odb"))
            if odb_files:
                odb_file = odb_files[0]
                print("Found ODB file: " + str(odb_file))
            else:
                print("Warning: ODB file not found: " + str(odb_file))
                return {"error": "ODB file not found"}

        # 使用parser模块读取结果
        from parser.odb_parser import parse_odb_file
        summary = parse_odb_file(str(odb_file))

        print("Model: " + str(summary.get('name', 'unknown')))
        print("Steps: " + str(list(summary.get('steps', {}).keys())))

        return summary

    def build_model_stages(self, task_plan: Dict[str, Any], execute_scripts: bool = True, max_retries: Optional[int] = None) -> Dict[str, Any]:
        """分阶段构建模型
        
        Args:
            task_plan: 任务计划字典（按模块分组的JSON格式）
            execute_scripts: 是否执行脚本（默认True，设为False则只生成脚本）
            max_retries: 最大重试次数（默认从配置读取）
            
        Returns:
            包含每个阶段执行结果的字典
        """
        from agent.code_generator import get_required_modules
        
        # 从配置读取最大重试次数
        if max_retries is None:
            max_retries = config.get_max_retries()
        
        modules = get_required_modules(task_plan)
        print("\nRequired modules: " + ", ".join(modules))
        
        model_name = task_plan.get("model_name", self.current_case)
        cae_file = str(self.workspace / (model_name + ".cae"))
        
        results = {
            "success": True,
            "stages": {},
            "cae_file": cae_file,
            "model_name": model_name,
            "scripts": {},
            "retries": {}
        }
        
        current_cae = None
        
        for module in modules:
            print("\n" + "=" * 50)
            print("Building stage: " + module.upper())
            print("=" * 50)
            
            retry_count = 0
            stage_success = False
            last_error = None
            previous_script = None
            module_cae_file = None
            
            while retry_count <= max_retries and not stage_success:
                if retry_count > 0:
                    print("\nRetry " + str(retry_count) + "/" + str(max_retries) + " for stage: " + module)
                    if last_error:
                        print("Previous error: " + last_error[:200])
                
                if retry_count == 0:
                    cae_file_to_use = current_cae
                else:
                    cae_file_to_use = module_cae_file
                
                script = self.code_generator.generate_module_script(
                    task_plan, 
                    module, 
                    working_dir=str(self.workspace),
                    cae_file=cae_file_to_use,
                    cae_filename=model_name,
                    previous_error=last_error,
                    previous_script=previous_script
                )
                
                script_path = self.workspace / ("abq_" + module + ".py")
                with open(script_path, "w", encoding="utf-8") as f:
                    f.write(script)
                
                with open(script_path, "r", encoding="utf-8") as f:
                    previous_script = f.read()
                
                results["scripts"][module] = str(script_path)
                print("Script saved: " + str(script_path))
                
                if not execute_scripts:
                    stage_success = True
                    results["stages"][module] = {"success": True, "script_only": True}
                    break
                
                if execute_scripts:
                    result = self.executor.run_cae_script(str(script_path), working_dir=str(self.workspace))
                    
                    time.sleep(1)
                    
                    rec_check = self.executor.check_rec_file_error(str(self.workspace))
                    rpy_check = self.executor.check_rpy_file_error(str(self.workspace))
                    dat_check = self.executor.check_dat_file_error(str(self.workspace))
                    
                    if result.get("success") and rec_check.get("success") and rpy_check.get("success") and dat_check.get("success"):
                        print("Stage " + module + " completed successfully")
                        results["stages"][module] = result
                        stage_success = True
                        if cae_file_to_use:
                            module_cae_file = cae_file_to_use
                    else:
                        if cae_file_to_use:
                            module_cae_file = cae_file_to_use
                        results["retries"][module] = retry_count
                        
                        error_parts = []
                        if not result.get("success"):
                            error_parts.append(result.get("error", result.get("stderr", "Unknown execution error")))
                        if not rec_check.get("success"):
                            error_parts.append("REC file error: " + rec_check.get("error_summary", "Unknown REC error"))
                        if not rpy_check.get("success"):
                            error_parts.append("RPY file error: " + rpy_check.get("error_summary", "Unknown RPY error"))
                        if not dat_check.get("success"):
                            error_parts.append("DAT file error: " + dat_check.get("error_summary", "Unknown DAT error"))
                        
                        last_error = "\n".join(error_parts)
                        print("Stage " + module + " failed: " + last_error[:200])
                        
                        if retry_count >= max_retries:
                            print("Max retries reached for stage: " + module)
                            results["success"] = False
                            results["stages"][module] = {
                                "success": False,
                                "error": last_error,
                                "retries": retry_count
                            }
                            break

                        retry_count += 1

            if not stage_success:
                print("\n" + "!" * 50)
                print("Stage " + module + " failed after " + str(max_retries + 1) + " attempts")
                print("Stopping workflow - remaining stages will not be executed")
                print("!" * 50)
                results["failed_stage"] = module
                return results

            current_cae = cae_file
        
        if results["success"] and execute_scripts:
            time.sleep(1)
            
            cae_path = Path(cae_file)
            if cae_path.exists():
                print("\nCAE文件已生成: " + cae_file)
                results["cae_file"] = cae_file
            else:
                print("\n警告: CAE文件未生成: " + cae_file)
                results["cae_file"] = None
            
            inp_file = str(self.workspace / (model_name + ".inp"))
            inp_path = Path(inp_file)
            if inp_path.exists():
                print("INP文件已生成: " + inp_file)
                results["inp_file"] = inp_file
            else:
                print("提示: INP文件未生成")
                results["inp_file"] = None
        
        return results

    def run_full_workflow(self, user_input: str, case_name: Optional[str] = None, execute_abaqus: bool = False) -> dict:
        """
        运行完整工作流程（带交互确认）

        Args:
            user_input: 用户输入的需求描述
            case_name: 案例名称
            execute_abaqus: 是否执行ABAQUS命令

        Returns:
            工作流执行结果
        """
        if case_name:
            self.create_case(case_name)
        else:
            case_name = "case" + str(self.case_counter)
            self.case_counter += 1
            self.create_case(case_name)

        results = {
            "case_name": case_name,
            "user_input": user_input,
            "steps": {}
        }

        try:
            # 1. 任务规划
            plan = self.plan_task(user_input)
            results["steps"]["plan"] = {"success": True, "data": plan}
            
            model_name = plan.get("model_name", case_name)

            # 2. 交互确认 (支持多轮调整)
            max_adjustments = 3
            adjustment_count = 0
            
            while True:
                print(json.dumps(plan, indent=2, ensure_ascii=False))
                
                print("\n请确认以上仿真参数是否正确?")
                print("  输入 'y' 或 'yes' 确认并继续")
                print("  输入修改意见来调整参数")
                print("  输入 'q' 或 'quit' 取消本次操作")
                print("  您也可以直接修改 demand.json 文件后按 y 确认")
                
                user_response = input("\n> ").strip()
                
                if user_response.lower() in ['y', 'yes', '是']:
                    demand_path = self.workspace / "demand.json"
                    with open(demand_path, 'r', encoding='utf-8') as f:
                        plan = json.load(f)
                    break
                
                elif user_response.lower() in ['q', 'quit', '取消', '退出']:
                    print("\n操作已取消")
                    results["overall_success"] = False
                    results["error"] = "用户取消操作"
                    return results
                
                elif adjustment_count >= max_adjustments:
                    print("\n已达到最大调整次数(" + str(max_adjustments) + "次)，请确认是否继续?")
                    print("  输入 'y' 确认当前参数")
                    print("  输入其他内容取消")
                    final_response = input("> ").strip()
                    if final_response.lower() in ['y', 'yes', '是']:
                        demand_path = self.workspace / "demand.json"
                        with open(demand_path, 'r', encoding='utf-8') as f:
                            plan = json.load(f)
                        break
                    else:
                        print("\n操作已取消")
                        results["overall_success"] = False
                        results["error"] = "用户取消操作"
                        return results
                
                else:
                    print("\n正在根据您的反馈调整参数...")
                    plan = self.planner.refine_plan(plan, user_response)
                    results["steps"]["plan"] = {"success": True, "data": plan}
                    model_name = plan.get("model_name", case_name)
                    
                    demand_path = self.workspace / "demand.json"
                    with open(demand_path, 'w', encoding='utf-8') as f:
                        json.dump(plan, f, ensure_ascii=False, indent=2)
                    print("需求文件已更新: " + str(demand_path))
                    
                    with open(demand_path, 'r', encoding='utf-8') as f:
                        updated_demand = json.load(f)
                    print("\n=== Updated Demand.json ===")
                    print(json.dumps(updated_demand, indent=2, ensure_ascii=False))
                    print("===========================\n")
                    
                    adjustment_count += 1
                    print("\n已进行 " + str(adjustment_count) + " 轮参数调整")

            # 3. 生成代码
            code = self.generate_code(plan)
            results["steps"]["code_generation"] = {"success": True}
            results["script_path"] = str(self.workspace / "abq_model.py")

            # 4. 构建模型（可选）
            if execute_abaqus:
                build_result = self.build_model(task_plan=plan)
                results["steps"]["model_building"] = build_result

                if not build_result.get('success'):
                    return results

                # 5. 运行分析（可选）
                analysis_result = self.run_analysis(task_plan=plan)
                results["steps"]["analysis"] = analysis_result

                if not analysis_result.get('success'):
                    return results

                # 6. 读取结果（可选）
                result_summary = self.read_results(analysis_result.get('job_name'))
                results["steps"]["results"] = {"success": True, "data": result_summary}
            else:
                print("\n" + "=" * 50)
                print("跳过ABAQUS执行（仅生成脚本）")
                print("=" * 50)
                print("\n脚本已保存到: " + str(self.workspace / "abq_model.py"))

            results["overall_success"] = True

        except Exception as e:
            results["overall_success"] = False
            results["error"] = str(e)
            print(f"\n错误: {e}")

        return results


def interactive_mode(agent: AbaqusAgent, execute_abaqus: bool = False, use_stages: bool = None):
    """交互模式"""
    if use_stages is None:
        use_stages = config.is_stages_mode()
    
    print("\n" + "=" * 60)
    print("ABAQUS Agent 交互模式")
    print("=" * 60)
    print("输入 'quit' 或 'exit' 退出")
    print("输入 'help' 查看帮助")
    print("输入 'stages' 或 'unified' 切换脚本模式")
    if execute_abaqus:
        print("\n当前模式: 生成脚本并执行ABAQUS")
    else:
        print("\n当前模式: 仅生成脚本（不执行ABAQUS）")
        print("          如需执行ABAQUS，请去掉 --no-execute 选项")
    if use_stages:
        print("当前脚本模式: 分阶段脚本（part/property/assembly/...）")
    else:
        print("当前脚本模式: 统一脚本（abq_model.py）")
    print("=" * 60)

    while True:
        print("\n请输入您的仿真需求:")
        user_input = input("> ").strip()

        if user_input.lower() in ['quit', 'exit', 'q']:
            print("再见!")
            break

        if user_input.lower() == 'help':
            print_help()
            continue

        if user_input.lower() in ('stages', 'unified'):
            use_stages = not use_stages
            if use_stages:
                print("已切换到分阶段脚本模式")
            else:
                print("已切换到统一脚本模式")
            continue

        if not user_input:
            continue

        try:
            if use_stages:
                # 1. 创建case
                agent.create_case()
                
                # 2. 解析任务
                planner = Planner(api_key=agent.api_key)
                task_plan = planner.analyze_requirement(user_input)
                
                # 3. 保存demand.json
                demand_path = agent.workspace / "demand.json"
                with open(demand_path, 'w', encoding='utf-8') as f:
                    json.dump(task_plan, f, ensure_ascii=False, indent=2)
                print("需求文件已保存: " + str(demand_path))
                
                use_skill = planner.generate_use_skill(task_plan)
                use_skill_path = agent.workspace / "use_skill.json"
                with open(use_skill_path, 'w', encoding='utf-8') as f:
                    json.dump(use_skill, f, ensure_ascii=False, indent=2)
                # 保存Skill文件索引
                print("Skill文件索引已保存: " + str(use_skill_path))
                
                print(json.dumps(task_plan, indent=2, ensure_ascii=False))
                
                print("\n请确认以上仿真参数是否正确?")
                print("  输入 'y' 或 'yes' 确认并继续")
                print("  输入修改意见来调整参数")
                print("  输入 'q' 或 'quit' 取消本次操作")
                print("  您也可以直接修改 demand.json 文件后按 y 确认")
                
                max_adjustments = 3
                adjustment_count = 0
                
                while True:
                    confirm = input("\n> ").strip()
                    
                    if confirm.lower() in ['y', 'yes', '是']:
                        with open(demand_path, 'r', encoding='utf-8') as f:
                            task_plan = json.load(f)
                        break
                    
                    elif confirm.lower() in ['q', 'quit', '取消', '退出']:
                        print("操作已取消")
                        break
                    
                    elif adjustment_count >= max_adjustments:
                        print("\n已达到最大调整次数(" + str(max_adjustments) + "次)，请确认是否继续?")
                        print("  输入 'y' 确认当前参数")
                        print("  输入其他内容取消")
                        final_confirm = input("> ").strip()
                        if final_confirm.lower() in ['y', 'yes', '是']:
                            with open(demand_path, 'r', encoding='utf-8') as f:
                                task_plan = json.load(f)
                            break
                        else:
                            print("操作已取消")
                            break
                    
                    else:
                        print("\n正在根据您的反馈调整参数...")
                        task_plan = planner.refine_plan(task_plan, confirm)
                        
                        with open(demand_path, 'w', encoding='utf-8') as f:
                            json.dump(task_plan, f, ensure_ascii=False, indent=2)
                        print("需求文件已更新: " + str(demand_path))
                        
                        with open(demand_path, 'r', encoding='utf-8') as f:
                            updated_demand = json.load(f)
                        print("\n=== Updated Demand.json ===")
                        print(json.dumps(updated_demand, indent=2, ensure_ascii=False))
                        print("===========================\n")
                        
                        adjustment_count += 1
                        print("\n已进行 " + str(adjustment_count) + " 轮参数调整")
                        print("\n请确认以上仿真参数是否正确?")
                        print("  输入 'y' 或 'yes' 确认并继续")
                        print("  输入修改意见来调整参数")
                        print("  输入 'q' 或 'quit' 取消本次操作")
                        print("  您也可以直接修改 demand.json 文件后按 y 确认")
                
                if confirm.lower() in ['q', 'quit', '取消', '退出']:
                    continue
                
                # 4. 从文件读取task_plan（确保使用最终确认的数据）
                demand_path = agent.workspace / "demand.json"
                with open(demand_path, 'r', encoding='utf-8') as f:
                    task_plan = json.load(f)
                
                # 5. 生成分阶段脚本
                results = agent.build_model_stages(task_plan, execute_scripts=execute_abaqus)
                print("\n生成的脚本:")
                for module, script_path in results.get("scripts", {}).items():
                    print("  - " + module + ": " + Path(script_path).name)
                print("\n任务结束。")
                break
            else:
                agent.run_full_workflow(user_input, execute_abaqus=execute_abaqus)
                print("\n任务结束。")
                break
        except Exception as e:
            print("错误: " + str(e))


def print_help():
    """打印帮助信息"""
    print("""
ABAQUS Agent 帮助:

命令:
  help          - 显示此帮助信息
  quit/exit/q   - 退出程序
  stages/unified  - 切换分阶段/统一脚本模式

使用示例:
  "创建一个长度为10米的简支梁，截面为0.2x0.4米，承受100kN集中荷载"
  "建立一个直径2米的圆柱壳，厚度10mm，承受1MPa外压"
  "分析一个2x1米的矩形板，厚度20mm，四边简支，承受10kPa压力"

脚本模式:
  分阶段模式: 生成多个脚本文件
    - abq_part.py (零件创建)
    - abq_property.py (材料和截面)
    - abq_assembly.py (装配)
    - abq_step.py (分析步)
    - abq_interaction.py (相互作用)
    - abq_load.py (边界条件和载荷)
    - abq_mesh.py (网格)
    - abq_optimization.py (优化)
    - abq_job.py (作业提交)
  
  统一模式: 生成单个脚本文件
    - abq_model.py

工作流程:
  1. 输入仿真需求
  2. 系统分析并显示仿真参数
  3. 用户确认参数（可提出修改意见）
  4. 生成ABAQUS Python脚本
  5. 执行ABAQUS建模和分析（可选）
""")
