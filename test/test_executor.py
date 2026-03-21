#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Executor 单元测试
"""

import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

import pytest

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class TestExecutorInit:
    """Executor 初始化测试"""

    def test_init_with_default_command(self):
        """测试默认命令初始化"""
        with patch('agent.executor.config') as mock_config:
            mock_config.get_abaqus_command.return_value = "abq2020"
            mock_config.get_working_dir.return_value = "workspace"

            from agent.executor import Executor

            executor = Executor()

            assert "abq2020" in executor.abaqus_command

    def test_init_with_custom_command(self):
        """测试自定义命令初始化"""
        with patch('agent.executor.config') as mock_config:
            mock_config.get_abaqus_command.return_value = "abq2020"
            mock_config.get_working_dir.return_value = "workspace"

            from agent.executor import Executor

            executor = Executor(abaqus_command="abq2019")

            assert "abq2019" in executor.abaqus_command


class TestExecutorRunCaescript:
    """运行 CAE 脚本测试"""

    @pytest.fixture
    def executor(self):
        """创建 Executor 实例"""
        with patch('agent.executor.config') as mock_config:
            mock_config.get_abaqus_command.return_value = "abq2020"
            mock_config.get_working_dir.return_value = "workspace"

            from agent.executor import Executor
            return Executor()

    def test_run_cae_script_file_not_found(self, executor):
        """测试脚本文件不存在"""
        result = executor.run_cae_script("nonexistent.py", working_dir="/tmp")

        assert result.get("success") == False
        assert "not found" in result.get("error", "").lower()

    def test_run_cae_script_success(self, executor):
        """测试成功运行脚本"""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value = Mock(returncode=0, stdout="Completed", stderr="")

            with patch('pathlib.Path.exists', return_value=True):
                result = executor.run_cae_script("test.py", working_dir="/tmp")

            assert result.get("success") == True

    def test_run_cae_script_failure(self, executor):
        """测试运行脚本失败"""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value = Mock(returncode=1, stdout="", stderr="Error message")

            with patch('pathlib.Path.exists', return_value=True):
                result = executor.run_cae_script("test.py", working_dir="/tmp")

            assert result.get("success") == False
            assert "returncode" in result

    def test_run_cae_script_timeout(self, executor):
        """测试脚本超时"""
        import subprocess

        with patch('subprocess.run') as mock_run:
            mock_run.side_effect = subprocess.TimeoutExpired("cmd", 300)

            with patch('pathlib.Path.exists', return_value=True):
                result = executor.run_cae_script("test.py", working_dir="/tmp", timeout=300)

            assert result.get("success") == False
            assert "timed out" in result.get("error", "").lower()

    def test_run_cae_script_exception(self, executor):
        """测试脚本异常"""
        with patch('subprocess.run') as mock_run:
            mock_run.side_effect = Exception("Test exception")

            with patch('pathlib.Path.exists', return_value=True):
                result = executor.run_cae_script("test.py", working_dir="/tmp")

            assert result.get("success") == False
            assert "error" in result


class TestExecutorRunJob:
    """运行作业测试"""

    @pytest.fixture
    def executor(self):
        """创建 Executor 实例"""
        with patch('agent.executor.config') as mock_config:
            mock_config.get_abaqus_command.return_value = "abq2020"
            mock_config.get_working_dir.return_value = "workspace"

            from agent.executor import Executor
            return Executor()

    def test_run_job_success(self, executor):
        """测试成功运行作业"""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value = Mock(returncode=0, stdout="Job completed", stderr="")

            result = executor.run_job("TestJob", "/tmp")

            assert result.get("success") == True

    def test_run_job_failure(self, executor):
        """测试作业运行失败"""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value = Mock(returncode=1, stdout="", stderr="Error")

            result = executor.run_job("TestJob", "/tmp")

            assert result.get("success") == False

    def test_run_job_with_cpus(self, executor):
        """测试使用多 CPU 运行作业"""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value = Mock(returncode=0, stdout="ok", stderr="")

            result = executor.run_job("TestJob", "/tmp", cpus=4)

            assert result.get("success") == True
            mock_run.assert_called_once()
            call_args = mock_run.call_args[0][0]
            assert "cpus=4" in call_args or "ncpus=4" in call_args


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
