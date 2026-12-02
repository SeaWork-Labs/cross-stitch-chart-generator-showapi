#!/usr/bin/env python3
"""
十字绣图纸生成器 - 异步任务查询接口（真实调用时使用）
调用方式: python scripts/query_task.py --task-id "任务ID"

功能说明:
    1. 入参校验：校验 task_id 有效性
    2. 数据清洗：去除 task_id / AppKey 首尾空白字符
    3. 参数格式化：对 task_id 进行 URL 路径编码，格式化查询参数
    4. 发起任务结果查询请求，返回任务状态与最终交付包 final_chart_package

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def query_task(task_id: str) -> dict:
    """
    查询异步任务结果

    Args:
        task_id: 异步任务ID（异步提交时返回）

    Returns:
        dict: 任务查询结果；任务完成后 showapi_res_body 中包含
              final_chart_package（图纸图像URL、色号对照表、用量统计、规格说明、构图信息）

    Raises:
        ValueError: 入参校验失败或凭证为空
        Exception: 网络请求失败或接口业务错误
    """
    # 0. 入参校验与数据清洗
    if task_id is None:
        raise ValueError("task_id 不能为空，请传入异步提交时返回的任务ID。")
    task_id = str(task_id).strip()  # 数据清洗：去除首尾空白字符
    if not task_id:
        raise ValueError("task_id 不能为空，请传入异步提交时返回的任务ID。")

    # 1. 获取凭证：优先环境变量，无则运行时交互式询问
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    app_key = app_key.strip()  # 数据清洗：去除首尾空白字符
    if not app_key:
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求（参数格式化：对 task_id 进行 URL 路径编码，防止特殊字符破坏路径）
    url = f"https://route.showapi.com/flow/task/query/{urllib.parse.quote(task_id, safe='')}"
    headers = {
        "Content-Type": "application/json"
    }

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key})
    full_url = f"{url}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(full_url, headers=headers, method="GET")

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 5. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except json.JSONDecodeError as e:
        raise Exception(f"响应解析失败: {str(e)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="十字绣图纸生成器 - 异步任务查询")
    parser.add_argument("--task-id", "-t", required=True, help="异步任务ID（异步提交时返回）")

    args = parser.parse_args()

    result = query_task(args.task_id)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()