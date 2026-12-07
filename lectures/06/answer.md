# 第6回 解答

## 演習

- STEP 1 のツールの名前：`glossary_search_glossary`
- STEP 2 の [tool call]：`[tool call]   glossary_search_glossary({'query': '3レベル'})`
- STEP 3 の [tool call]：`[tool call]   fetch_fetch({'url': 'https://modelcontextprotocol.io/'})`
- STEP 4 の [tool call]：`[tool call]   aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Amazon S3 バージョニング 概要'})`／`[tool call]   aws_aws___search_documentation({'search_phrase': 'Using versioning in S3 buckets', 'topics': ['general']})`
- 気づき・疑問：
  - 設定ファイル（`app/mcp_servers.json`）に数行足すだけで，エージェントのコードを変えずにツールが増えた．`command` のサーバー（glossary・fetch）は自分の Codespaces で起動し，`url` のサーバー（aws）は外部で動いているものに接続する．ツール名は「サーバー名_ツール名」になるので，複数のサーバーに同じ名前のツールがあっても区別できる．
  - fetch の説明文は英語で，2文目に「本来はインターネットにアクセスできず断るよう言われていたが，このツールでアクセスできるようになった」という，モデルへの指示のような文が入っていた．他人が書いた説明文が，そのままモデルへの指示として渡ることを確かめられた．外部のサーバーを足す前に，提供元・説明文・リスク（fetch は内部のアドレスにも届き得る，aws には質問内容が送られる）を確かめる必要がある．
  - aws サーバーは 5 個のツールを公開し，説明文も長い．入力トークンは STEP 2 の 715 から，STEP 3 で 2,230，STEP 4 で 11,309 に増えた．ツールを足すほど，説明文の分だけ毎回の入力が増える．
  - 各 STEP の usage：STEP 2 `[usage] 入力 715 tokens / 出力 146 tokens / モデル応答 2 回`／STEP 3 `[usage] 入力 2,230 tokens / 出力 109 tokens / モデル応答 2 回`／STEP 4 `[usage] 入力 11,309 tokens / 出力 144 tokens / モデル応答 3 回`

## 宿題

- 取り組んだレベル：実装
- やったこと：
  - `app/mcp_server.py` に `make_quiz(lecture: int)` を書き，`server.tool()(make_quiz)` で MCP のツールとして公開した（第3回の make_quiz は main に入っていないため，サーバー側に書いた）．エージェント側（`app/mcp_agent.py`）は変えていない．
  - 回が範囲外（1 未満，または用語集にある最後の回より大きい）のときは「第N回はこの講座の範囲外のため，クイズを作れません．lecture には 第1回，… のどれかを指定してください．」を，範囲内でも用語がない回（第5回）のときは「用語集にまだ登録されていない」ことと作れる回を，`return` で返すようにした．
  - 比較のため，`RAISE_ON_OUT_OF_RANGE = True` にすると同じ文を `ValueError` で `raise` するようにし，両方を `--trace` で確かめた（確かめたあと `False` に戻した）．
  - `tests/test_make_quiz.py` に，範囲内・範囲外（0，-1，99）・用語のない回・raise のときのテストを足した．
- 結果：
  - エージェント側を変えずに，一覧のツールが 8 個になり，`glossary_make_quiz` が増えた．
  - 「第2回のクイズを作って」：`[tool call]   glossary_make_quiz({'lecture': 2})` → 回答「それでは、第2回の確認問題（復習クイズ）を出題します！ **【第2回 確認問題】** Q. 「Hugging Face Hub」の意味は何でしょうか？ --- 考えてみてくださいね。答えを確認したいときはいつでもお声がけください！ （関連：第2回）」
  - 「第99回のクイズを作って」（return）：`[tool call]   glossary_make_quiz({'lecture': 99})`，`[tool return] glossary_make_quiz -> 第99回はこの講座の範囲外のため、クイズを作れません。lecture には 第1回、第2回、第3回、第4回、第6回 のどれかを指定してください。…` → 回答「第99回はこの講座の範囲外のため、クイズを作れません。 この講座で対応している回は **第1回、第2回、第3回、第4回、第6回** です。 もしよろしければ、いずれかの回の復習クイズを作成いたしますので、ご希望の回をお知らせください！」
  - 同じ質問（raise）：ツールの呼び出し 1 回，`[tool error]  glossary_make_quiz -> Error executing tool make_quiz` → 回答「申し訳ありません。第99回という回は設定されていません。 現在用意されている回の範囲内で確認問題を作成することができます。何回目のクイズをご希望ですか？（または、「全何回ですか？」などのご質問もお気軽にどうぞ）」
  - `uv run pytest -q`：34 passed in 4.43s
- 気づき・疑問：
  - `return` した文は `[tool return]` としてそのままモデルに渡り，モデルは「第99回は範囲外」であることと，作れる回（第1・2・3・4・6回）を利用者に案内できた．
  - `raise` した場合，サーバーは想定外の例外として扱い，モデルに渡ったのは `Error executing tool make_quiz` という一般的な文だけだった（例外に書いた案内文は，サーバー側のログにしか出なかった）．そのためモデルは「第99回は設定されていない」とは答えたが，作れる回を示せず，利用者に聞き返すだけになった．
  - 範囲外のように利用者の入力が原因の失敗は，直し方を書いた文を `return` で返すほうが，モデルを通して利用者に伝わる．例外は，プログラムの不具合のような想定外のときに使うものだと分かった．
  - ツールを 8 個にすると，クイズの質問だけでも入力が 5,749 tokens になった．使うサーバーだけをつなぐ，説明文を短くするなどの工夫が要る．
  - 疑問：MCP の Python SDK には `ToolError` という例外もある．これで `raise` すれば案内文がモデルに渡るのかを次に確かめたい．また，範囲（最後の回）を用語集から決めているので，講座の全回数を定数で持つべきかも考えたい．
