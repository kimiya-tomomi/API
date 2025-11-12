"""
Google ドキュメント作成プログラム
このプログラムは、Google Docs API を使って新しいドキュメントを作り、
テキストを書き込みます。
"""

import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Google に「このプログラムは何をしますか？」と伝える設定
# 'documents' = ドキュメントを読み書きできます
SCOPES = ['https://www.googleapis.com/auth/documents']


def authenticate():
    """
    Google にログインする関数
    最初の1回だけブラウザが開いて「許可しますか？」と聞かれます
    """
    creds = None
    
    # token.json というファイルがあれば、前回のログイン情報を使う
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # ログイン情報がないか、古くなっている場合
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            # 古い場合は、新しくする
            print("ログイン情報を更新しています...")
            creds.refresh(Request())
        else:
            # 初めての場合は、ブラウザでログイン
            print("ブラウザが開きます。Google アカウントでログインしてください。")
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # 次回のために、ログイン情報を保存
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    
    print("✅ ログイン成功！")
    return creds


def create_document(service, title):
    """
    新しいドキュメントを作る関数
    
    引数:
        service: Google Docs API を使うための道具
        title: ドキュメントのタイトル（名前）
    
    戻り値:
        作ったドキュメントの ID（住所のようなもの）
    """
    print(f"📄 '{title}' というドキュメントを作っています...")
    
    # 新しいドキュメントを作る指示
    document = service.documents().create(body={'title': title}).execute()
    
    # ドキュメントの ID を取得
    document_id = document.get('documentId')
    
    print(f"✅ ドキュメントを作りました！ ID: {document_id}")
    return document_id


def insert_text(service, document_id, text):
    """
    ドキュメントに文字を書き込む関数
    
    引数:
        service: Google Docs API を使うための道具
        document_id: 書き込むドキュメントの ID
        text: 書き込む文章
    """
    print(f"✏️ 文字を書き込んでいます: '{text}'")
    
    # 文字を書き込む指示
    # index 1 = ドキュメントの一番最初
    requests = [
        {
            'insertText': {
                'location': {
                    'index': 1,  # 一番最初の位置
                },
                'text': text
            }
        }
    ]
    
    # Google に指示を送る
    service.documents().batchUpdate(
        documentId=document_id,
        body={'requests': requests}
    ).execute()
    
    print("✅ 文字を書き込みました！")


def main():
    """
    メインの処理
    プログラムを実行すると、この関数が動きます
    """
    print("=" * 50)
    print("🚀 Google ドキュメント作成プログラム")
    print("=" * 50)
    print()
    
    try:
        # 1. Google にログイン
        creds = authenticate()
        print()
        
        # 2. Google Docs API を使う準備
        service = build('docs', 'v1', credentials=creds)
        
        # 3. 新しいドキュメントを作る
        document_title = "自動作成されたドキュメント"
        document_id = create_document(service, document_title)
        print()
        
        # 4. ドキュメントに文字を書き込む
        text_to_insert = "こんにちは！これはテストです"
        insert_text(service, document_id, text_to_insert)
        print()
        
        # 5. 完成！リンクを表示
        print("=" * 50)
        print("🎉 完成しました！")
        print("=" * 50)
        print()
        print("📎 ドキュメントのリンク:")
        print(f"https://docs.google.com/document/d/{document_id}/edit")
        print()
        print("👆 このリンクをブラウザで開くと、作ったドキュメントが見られます！")
        
    except FileNotFoundError:
        print()
        print("❌ エラー: credentials.json が見つかりません")
        print("Google Cloud Console からダウンロードした認証ファイルを")
        print("このプログラムと同じフォルダに置いてください。")
        print()
    except Exception as e:
        print()
        print(f"❌ エラーが発生しました: {e}")
        print()


# プログラムを実行
if __name__ == '__main__':
    main()

