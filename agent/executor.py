import subprocess
import os
from pathlib import Path
from typing import Dict, Any, Optional
import time
import sys

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from utils.config import config


class Executor:
    """ABAQUS任务执行器"""

    def __init__(self, abaqus_command: str = None):
        self.abaqus_command = abaqus_command or config.get_abaqus_command()
        self.workspace = Path(__file__).parent.parent / config.get_working_dir()

    def run_cae_script(self, script_path: str, working_dir: Optional[str] = None, timeout: int = 300) -> Dict[str, Any]:
        """运行ABAQUS CAE脚本
        
        Args:
            script_path: 脚本路径
            working_dir: 工作目录
            timeout: 超时时间（秒），默认300秒
        """
        script_path = Path(script_path).resolve()

        if not script_path.exists():
            return {
                "success": False,
                "error": "Script file not found: " + str(script_path)
            }

        cmd = self.abaqus_command + " cae noGUI=" + str(script_path)

        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                cwd=working_dir or str(script_path.parent),
                timeout=timeout
            )

            if result.returncode != 0:
                error_msg = "ABAQUS CAE Error (return code: " + str(result.returncode) + ")\n"
                if result.stderr:
                    error_msg += "STDERR: " + result.stderr + "\n"
                if result.stdout:
                    error_msg += "STDOUT: " + result.stdout + "\n"
                return {
                    "success": False,
                    "returncode": result.returncode,
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "error": error_msg
                }

            return {
                "success": True,
                "returncode": 0,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Script execution timed out after " + str(timeout) + " seconds"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def run_job(self, job_name: str, working_dir: str, cpus: int = 1) -> Dict[str, Any]:
        """运行ABAQUS作业"""
        working_path = Path(working_dir).resolve()

        cmd = self.abaqus_command + " job=" + job_name + " cpus=" + str(cpus) + " interactive"

        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                cwd=working_path
            )

            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def run_python_script(self, script_path: str, working_dir: Optional[str] = None) -> Dict[str, Any]:
        """使用ABAQUS Python运行脚本"""
        script_path = Path(script_path).resolve()

        cmd = self.abaqus_command + " python " + str(script_path)

        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                cwd=working_dir or str(script_path.parent)
            )

            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def check_job_status(self, job_name: str, working_dir: str) -> str:
        """检查作业状态"""
        working_path = Path(working_dir)
        status_files = {
            "running": working_path / (job_name + ".lck"),
            "completed": working_path / (job_name + ".sta"),
            "msg": working_path / (job_name + ".msg"),
            "dat": working_path / (job_name + ".dat")
        }

        if status_files["running"].exists():
            return "running"

        sta_file = status_files["completed"]
        if sta_file.exists():
            with open(sta_file, 'r') as f:
                content = f.read()
                if "COMPLETED SUCCESSFULLY" in content:
                    return "completed"
                elif "ABORTED" in content or "FAILED" in content:
                    return "failed"

        return "unknown"

    def create_case_directory(self, case_name: str) -> Path:
        """创建案例工作目录"""
        case_dir = self.workspace / case_name
        case_dir.mkdir(parents=True, exist_ok=True)
        return case_dir

    def save_script(self, script_content: str, case_name: str, script_name: str) -> Path:
        """保存脚本到案例目录"""
        case_dir = self.workspace / case_name
        case_dir.mkdir(parents=True, exist_ok=True)
        script_path = case_dir / script_name
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)
        return script_path

    def check_rec_file_error(self, working_dir: str) -> Dict[str, Any]:
        """检查 .rec 文件中是否有错误
        
        Args:
            working_dir: 工作目录
            
        Returns:
            包含错误信息的字典，如果没有错误则 success 为 True
            包含错误行、错误上面的多行代码（用于定位问题代码）
        """
        working_path = Path(working_dir)
        
        rec_files = list(working_path.glob("abaqus*.rec"))
        if not rec_files:
            rec_files = list(working_path.glob("*.rec"))
        
        if not rec_files:
            return {"success": True, "error": None}
        
        latest_rec = max(rec_files, key=lambda f: f.stat().st_mtime)
        
        try:
            with open(latest_rec, 'r', encoding='mbcs', errors='ignore') as f:
                content = f.read()
            
            error_patterns = [
                "TypeError:",
                "AttributeError:",
                "NameError:",
                "SyntaxError:",
                "ValueError:",
                "KeyError:",
                "IndexError:",
                "RuntimeError:",
                "found GeomSequence, expecting",
                "found Set, expecting",
                "found CellArray, expecting",
                "expecting Region",
            ]
            
            errors_found = []
            lines = content.split('\n')
            for i, line in enumerate(lines):
                for pattern in error_patterns:
                    if pattern in line:
                        prev_lines = []
                        for j in range(max(0, i-5), i):
                            if lines[j].strip() and not lines[j].startswith("#"):
                                prev_lines.append(lines[j].strip())
                        
                        context_code = "\n".join(prev_lines[-3:]) if prev_lines else ""
                        
                        errors_found.append({
                            "line_number": i + 1,
                            "error_line": line.strip(),
                            "previous_code": context_code
                        })
            
            if errors_found:
                detailed_errors = []
                for err in errors_found[:3]:
                    detailed = f"Error: {err['error_line']}"
                    if err['previous_code']:
                        detailed += f"\nPrevious code:\n{err['previous_code']}"
                    detailed_errors.append(detailed)
                
                return {
                    "success": False,
                    "rec_file": str(latest_rec),
                    "errors": errors_found,
                    "error_summary": "\n\n".join(detailed_errors)
                }
            
            return {"success": True, "error": None}
            
        except Exception as e:
            return {"success": True, "error": None, "read_error": str(e)}

    def check_rpy_file_error(self, working_dir: str) -> Dict[str, Any]:
        """检查最新的 .rpy 文件中是否有错误
        
        Args:
            working_dir: 工作目录
            
        Returns:
            包含错误信息的字典，如果没有错误则 success 为 True
            包含错误行、错误上面的一行代码、文件路径等信息
        """
        working_path = Path(working_dir)
        
        rpy_files = list(working_path.glob("abaqus*.rpy"))
        if not rpy_files:
            rpy_files = list(working_path.glob("*.rpy"))
        
        if not rpy_files:
            return {"success": True, "error": None, "note": "No .rpy file found"}
        
        latest_rpy = max(rpy_files, key=lambda f: f.stat().st_mtime)
        
        try:
            with open(latest_rpy, 'r', encoding='mbcs', errors='ignore') as f:
                content = f.read()
            
            error_patterns = [
                "TypeError:",
                "AttributeError:",
                "NameError:",
                "SyntaxError:",
                "ValueError:",
                "KeyError:",
                "IndexError:",
                "RuntimeError:",
                "Error:",
                "FAILED",
                "failed",
            ]
            
            errors_found = []
            lines = content.split('\n')
            for i, line in enumerate(lines):
                line_lower = line.lower()
                if line.startswith("#*"):
                    for pattern in error_patterns:
                        if pattern.lower() in line_lower:
                            prev_line = lines[i-1].strip() if i > 0 else ""
                            errors_found.append({
                                "line_number": i + 1,
                                "error_line": line.strip(),
                                "previous_line": prev_line,
                            })
                            break
            
            if errors_found:
                detailed_errors = []
                for err in errors_found[:3]:
                    detailed_errors.append(
                        f"Error: {err['error_line']}\n"
                        f"Previous code: {err['previous_line']}"
                    )
                
                return {
                    "success": False,
                    "rpy_file": str(latest_rpy),
                    "errors": errors_found,
                    "error_summary": "\n\n".join(detailed_errors)
                }
            
            return {"success": True, "error": None, "rpy_file": str(latest_rpy)}
            
        except Exception as e:
            return {"success": True, "error": None, "read_error": str(e)}
