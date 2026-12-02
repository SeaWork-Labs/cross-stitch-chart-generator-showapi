#!/usr/bin/env python3
"""
十字绣图纸生成器 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --img-url "https://example.com/photo.png" --grid-density "14ct" --async

功能说明:
    1. 向工作流提交十字绣图纸生成任务（照片 img_url + 绣布目数 grid_density）
    2. 支持异步（async，推荐，仅返回 task_id）与同步（sync）两种调用模式
    3. 实现 API 网络请求、接口调用、响应处理与异常捕获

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


def execute_task(
    img_url: str,
    grid_density: str = "14ct",
    mode: str = "sync"
) -> dict:
    """
    执行十字绣图纸生成任务

    Args:
        img_url: 原图图片URL或Base64编码字符串（必填），支持全家福、宠物、风景等任意照片
        grid_density: 绣布目数规格（CT值），影响针数计算密度，如 14ct、11ct，默认 14ct
        mode: 调用模式，async（异步，仅返回task_id）或 sync（同步等待），默认 sync

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的接口响应；
              异步模式下 showapi_res_body 中包含唯一 task_id

    Raises:
        ValueError: 入参校验失败或凭证为空
        Exception: 网络请求失败或接口业务错误
    """
    # 0. 入参校验
    if not img_url or not str(img_url).strip():
        raise ValueError("img_url 不能为空，请提供原图图片URL或Base64编码字符串。")

    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求
    url = "https://route.showapi.com/flow/execute/6a5722803c51f27b2a00e921"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（数据清洗：去除首尾空白字符；grid_density 为空时回退默认值）
    payload = {
        "img_url": str(img_url).strip(),
        "grid_density": str(grid_density).strip() or "14ct"
    }

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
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
    parser = argparse.ArgumentParser(description="十字绣图纸生成器 - 执行任务")
    parser.add_argument("--img-url", "-i", required=True, help="原图图片URL或Base64编码字符串（必填）")
    parser.add_argument("--grid-density", "-g", default="14ct", help="绣布目数规格（CT值），如 14ct、11ct，默认14ct")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync",
                        help="使用异步模式（推荐，仅返回task_id）")

    args = parser.parse_args()

    result = execute_task(
        img_url=args.img_url,
        grid_density=args.grid_density,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()