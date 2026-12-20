"""第6回: 用語集と各回の要点を MCP サーバーとして公開する。

使い方:
    uv run python -m app.mcp_agent --list-tools     # このサーバーが公開するツールを一覧する（APIキー不要）
    uv run python -m app.mcp_server --http          # Streamable HTTP で起動する（http://127.0.0.1:8000/mcp）

引数なしで実行すると stdio（標準入出力）で待ち受ける。これは MCP クライアント（app.mcp_agent など）が
サブプロセスとして起動する使い方なので、手で実行すると入力待ちのまま止まって見える。

第3回では tools.py の関数を agent.py に直接登録した。MCP サーバーにすると、同じ関数を
エージェントのプログラム（app/mcp_agent.py）からも、MCP に対応したほかのソフトウェアからも、
共通の手順で使えるようになる。
"""

import argparse
import json
import random

from mcp.server.mcpserver import MCPServer

from app import tools

# サーバーの名前と説明。クライアントに表示される（設定ファイル側のキー "glossary" とは別物）
server = MCPServer(
    "aie2026-glossary",
    instructions="AIE2026（AIエンジニアリング実践講座）の用語集と各回の要点を提供する。",
)

# 第3回と同じ関数を、そのまま MCP のツールとして公開する。docstring と型ヒントが説明文になる
server.tool()(tools.search_glossary)

# TODO(宿題・基礎): get_lecture_summary も公開しよう

# 宿題（実装）: 範囲外の回を「例外」にするか「メッセージを返す」かを切り替える（比較用）
RAISE_ON_OUT_OF_RANGE = False


def _quiz_lectures() -> list[int]:
    """クイズを作れる回（用語集に用語がある回）の番号を、小さい順に返す。"""
    return sorted({e["lecture"] for e in tools.load_glossary()})


def make_quiz(lecture: int) -> str:
    """指定した回（1始まりの整数）の用語から確認問題を1問作り、問題と答えを返す。

    「第2回の確認問題を出して」「第3回の復習クイズがほしい」のように、
    ある回の確認問題・復習問題を求められたときに使う。lecture には回の番号を入れる。
    返り値の question を出題し、answer（用語集の定義）を答えとして示す。
    回が範囲外のときは、作れる回を案内する文を返すので、それを利用者にそのまま伝える。
    """
    available = _quiz_lectures()
    names = "、".join(f"第{n}回" for n in available)
    if lecture < 1 or lecture > max(available):
        message = (
            f"第{lecture}回はこの講座の範囲外のため、クイズを作れません。"
            f"lecture には {names} のどれかを指定してください。"
        )
    elif lecture not in available:
        message = (
            f"第{lecture}回の用語は、用語集にまだ登録されていないため、クイズを作れません。"
            f"クイズを作れる回: {names}"
        )
    else:
        term = random.choice([e for e in tools.load_glossary() if e["lecture"] == lecture])
        return json.dumps(
            {"question": f"「{term['term']}」の意味は？", "answer": term["definition"], "lecture": lecture},
            ensure_ascii=False,
        )
    if RAISE_ON_OUT_OF_RANGE:
        raise ValueError(message)
    return message


server.tool()(make_quiz)


def main() -> None:
    parser = argparse.ArgumentParser(description="用語集 MCP サーバー")
    parser.add_argument("--http", action="store_true", help="Streamable HTTP で起動する（既定は stdio）")
    args = parser.parse_args()
    if args.http:
        print("MCP サーバーを http://127.0.0.1:8000/mcp で起動します（Ctrl+C で停止）")
        server.run(transport="streamable-http")
    else:
        # stdio では標準出力がプロトコルの通信路になるので、print してはいけない
        server.run()


if __name__ == "__main__":
    main()
