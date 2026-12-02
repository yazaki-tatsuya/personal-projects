import json
import requests
import env

COG_SEARCH_URL = env.get_env_variable("COG_SEARCH_URL")
COG_SEARCH_KEY = env.get_env_variable("COG_SEARCH_KEY")

def search_data_from_azure_storage(param: str) -> dict:
    """
    セマンティック機能を使用して、指定されたコンテナに格納されている情報を検索する

    Args:
        param (str): セマンティック検索で使用する検索パラメータ。日本語のテキストを指定することができます。

    Returns:
        dict: セマンティック検索結果の辞書。検索結果に関連する情報が含まれます。
    """
    headers = {
        "api-key": COG_SEARCH_KEY,
        # "orderby": "@search.rerankerScore desc",
    }
    params = {
        "api-version": "2021-04-30-Preview"
    }
   
    query = {
        "queryType": "semantic",  # クエリのタイプを指定（セマンティック検索を実行）
        "queryLanguage": "ja-jp",  # クエリの言語を指定（日本語で検索を行う）
        "search": param,  # 検索に使用するパラメータを指定（セマンティック検索のクエリテキスト）
        "semanticConfiguration": "semantic-test",  # 使用するセマンティック構成の名前を指定
        "searchFields": "",  # 検索対象のフィールドを指定するが、空の場合は全フィールドを対象とする
        "speller": "none",  # スペルチェックの設定を指定（noneならスペルチェックを行わない）
        "answers": "extractive|count-3",  # 抽出される回答（関連テキスト）の種類と数を指定
        "captions": "extractive",  # 抽出される回答の種類を指定（この場合は抽出のみ）
        "highlightPreTag": "<strong>",  # ハイライト表示のためのタグ（前側）を指定
        "highlightPostTag": "</strong>",  # ハイライト表示のためのタグ（後側）を指定
        "select": "metadata_storage_name",  # 検索結果に含めるフィールドを指定する
        "count": True,  # 検索結果の総数を取得するかどうかを指定（Trueなら取得する）
        "top": 3,  # 検索結果から上位何件を取得するかを指定する
    }  

    response = requests.post(COG_SEARCH_URL, headers=headers, json=query, params=params)
    result = response.json()
    return result

def main():

    # リクエストのクエリパラメータ
    search_query: str = "人事" 

    # セマンティック検索の実行
    search_result = search_data_from_azure_storage(search_query)

    print("============================= 検索結果START =============================")
    print(json.dumps(search_result, indent=4, ensure_ascii=False))
    print("============================== 検索結果END ==============================")

if __name__ == '__main__':
    main()