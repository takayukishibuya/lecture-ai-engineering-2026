# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書いていない．plan とログは mask（伏せ字）を通した結果から貼った． -->

- STEP 3 の plan の最後の行：Plan: 36 to add, 0 to change, 0 to destroy.
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：Apply complete! Resources: 36 added, 0 changed, 0 destroyed.[0m
- STEP 4 の `cloudfront_distribution_id`：E35KZOYWLXC2P0
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：HTTP/2 401
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-13T15:29:43.022000+00:00 2026/12/13/[$LATEST]5b5d4b2ac12e48a1bb60c1e2c5b0acff Using model: us.amazon.nova-lite-v1:0
2026-12-13T15:29:44.100000+00:00 2026/12/13/[$LATEST]5b5d4b2ac12e48a1bb60c1e2c5b0acff Bedrock response: {"output": {"message": {"content": [{"text": "AIエンジニアリングは、機械学習モデルや人工知能システムを設計、開発、実装、維持するプロセスを指し、専門的な知識と技術を駆使してAIの可能性を最大限に引き出すことを目的としています。これは、エンジニアリングの原則をAIの分野に適用し、実用的で信頼性の高いAIシステムを構築することに重点を置いています。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 14, "outputTokens": 100, "totalTokens": 114, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-13T15:29:44.103000+00:00 2026/12/13/[$LATEST]5b5d4b2ac12e48a1bb60c1e2c5b0acff REPORT RequestId: 47bc49ef-de29-4be7-90e9-225be03d08e3	Duration: 2849.51 ms	Billed Duration: 3135 ms	Memory Size: 128 MB	Max Memory Used: 90 MB	Init Duration: 284.96 ms
```

- 気づき・疑問：
  - plan は作成（add）だけで，削除や置き換えがないことを確かめてから apply した．保存した plan（`day7.tfplan`）を apply に渡すので，読んだ内容だけが反映される．
  - ログインせずに API を呼ぶと，API Gateway が Cognito のトークンを確かめて 401 を返した．このとき Lambda は呼ばれないので，Lambda のログにも残らない．
  - 共有の Bedrock への切り替え：なし（自分のアカウントの Bedrock で動いた）．

## 宿題

- どこまで進んだか：基礎 / 実装（発展1・発展2 は行っていない）
- やったこと：初回デプロイ・動作確認・月額試算（基礎），`model_id` を Nova Lite から Nova Micro に変えて再デプロイし，同じ質問で前後を比べてから元に戻した（実装）．最後に片付けた．
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
  - 動作：使ったモデルは us.amazon.nova-lite-v1:0．1 回の質問で，入力 14 トークン，出力 100 トークン（stopReason：end_turn），Lambda の実行時間は 2850 ms（コールドスタートを含む）．時刻とリクエスト ID は上のログのとおり．
  - 公開範囲：
    - 画面の URL（CloudFront）は誰でも開けるが，ログインしないとチャットは使えない．ログインできるのは `allowed_emails` に書いた自分のアドレスだけで，画面からのサインアップもできない（Create Account のタブがない）．
    - API は，Cognito のトークンがないと API Gateway が 401 を返す（`curl` で確認）．URL を知っているだけでは使えない．
    - 画面の URL は人に教えず，提出物にも書かない．
  - 構成（`terraform state list` の 36 個のリソースを，役割ごとに分けた）：
    - 画面の配信（CDN）：`aws_cloudfront_distribution.website`，`aws_cloudfront_origin_access_control.website`
    - 画面ファイルの保存：`aws_s3_bucket.website`，`aws_s3_bucket_cors_configuration.website`，`aws_s3_bucket_policy.website`，`aws_s3_bucket_public_access_block.website`，ほか
    - 利用者の認証：`aws_api_gateway_authorizer.cognito`，`aws_cognito_user.allowed[0]`，`aws_cognito_user_pool.chatbot`，`aws_cognito_user_pool_client.chatbot`
    - API の入口：`aws_api_gateway_integration.chat_post`，`aws_api_gateway_method.chat_post`，`aws_api_gateway_rest_api.chatbot`，`aws_api_gateway_stage.prod`
    - アプリの処理：`aws_lambda_function.chat`，`aws_lambda_permission.api_gateway`
    - 回答の生成（Bedrock を呼ぶ権限）：`aws_iam_role.chat_lambda`，`aws_iam_role_policy.chat_lambda_bedrock`
    - ログ：`aws_cloudwatch_log_group.chat_lambda`
  - 月額試算（推論だけ）：
    - 前提：利用者 100 人 × 1 日 10 回 × 20 日 = 20,000 回／月．1 回あたりのトークン数は STEP 5 のログの値（入力 14，出力 100）を使った．単価は Amazon Nova Lite（米国・Standard）の入力 $0.06，出力 $0.24（100 万トークンあたり．講義資料の値を使い，Bedrock の料金ページで確かめる）．
    - 計算：20,000 ×（14 × 0.06 ＋ 100 × 0.24）÷ 1,000,000 ＝ **約 $0.50／月**（1 回あたり約 $0.000025）．
    - 会話を続けると，それまでの会話も入力に入るので，トークン数は増える．講義資料と同じく 1 回あたり入力 2,000・出力 500 トークンと置くと，約 $4.80／月になる．
    - Lambda・API Gateway・CloudFront・S3・CloudWatch Logs の料金は，この金額に含めていない（無料利用枠を引く前の金額は，それぞれの料金ページで確かめる）．
- AI ツールを使った箇所と、自分で確かめた範囲：手順のコマンド，記録を伏せ字にして集めるスクリプト，この answer.md の下書き（記録からの自動作成）は Claude（AI）に作ってもらった．plan で作成だけであること，ブラウザでのログインと回答，`curl` の 401，ログの内容，実装の plan の差分と前後の回答，片付けの結果は，自分で実行して画面で確かめた．
- 気づき・疑問：
  - Terraform では，コードと state と実物を照らし合わせて plan が作られるので，apply の前に「何が・どこに・いくつ作られるか」を読める．state を S3 に置いたので，Codespace を作り直しても片付けられる．
  - Codespaces を止めても AWS の料金は止まらないので，使い終わったら destroy まで行う必要がある．
  - 疑問：実際の運用では，plan の確認と apply を人が手で行うのではなく，CI/CD の承認でどう行うのか．

### 実装 の記録

- 変更したところと理由：`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` から `us.amazon.nova-micro-v1:0` に変えた．より安いモデルで，同じ質問への回答と速さがどう変わるかを確かめるため．変えたのは 1 か所だけ．
- plan の差分（最後の行と、変わるリソース）：Plan: 0 to add, 1 to change, 0 to destroy．変わるのは `aws_lambda_function.chat` の環境変数 `MODEL_ID` だけ（update in-place）で，作り直しや削除はなかった．
```text
# aws_lambda_function.chat will be updated in-place
~ "MODEL_ID"                = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"
~ model_id                   = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"
```
- 変更の前後の結果（同じ質問での違い）：質問は「AIエンジニアリングとは何か、2文で説明して」．画面を通さずに Lambda を直接呼んで（`aws lambda invoke`）同じ質問を送った．
  - 変更前（us.amazon.nova-lite-v1:0）：入力 14／出力 82 トークン，実行時間 925 ms．回答「AIエンジニアリングは、人工知能技術を開発、実装、および維持するためのシステムとプロセスを設計・構築する工学分野です。この分野は、データサイエンス、機械学習、ソフトウェアエンジニアリングの原則を組み合わせて、実用的で信頼性の高いAIシステム…」
  - 変更後（us.amazon.nova-micro-v1:0）：入力 14／出力 95 トークン，実行時間 2717 ms（コールドスタートを含む）．回答「AIエンジニアリングは、人工知能（AI）システムを設計、開発、実装、および維持するためのプロセスを指します。この分野では、データの収集と処理、機械学習アルゴリズムの適用、モデルのトレーニング、そして最終的なシステムのテストと監視が行なわれ、…」
  - apply の結果：Apply complete! Resources: 0 added, 1 changed, 0 destroyed.[0m
  - ログの `Using model:` の行が変わったので，変更が公開版に反映されたことを確かめられた．どちらも 2 文で答え，内容の大きな差はなかった．
  - 変更直後の 1 回目は，Lambda の設定が変わって新しい実行環境が起動する（コールドスタート）ため，実行時間はそのぶん長くなる．モデルの速さを比べるには，同じ条件（温まった状態）で何回か測る必要がある．
- 戻し方と、戻した結果：`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` に書き直し（Git に入っていないので手で戻す），plan → apply した．plan の最後の行は「Plan: 0 to add, 1 to change, 0 to destroy.」．戻したあと，同じ質問でログの `Using model:` が us.amazon.nova-lite-v1:0 になったことを確かめた．

### 発展1 の記録

- 行っていない．

### 発展2 の記録

- 行っていない．

## 片付け

- 片付けの状況：済
- `terraform destroy` の最後の行：Apply complete! Resources: 0 added, 0 changed, 36 destroyed.[0m（`terraform plan -destroy -out=destroy.tfplan` で「36 to destroy」だけであることを読んでから，その plan を apply した）
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：削除するには、バケット名を入力してください: Versions: 15 件を削除しました。
