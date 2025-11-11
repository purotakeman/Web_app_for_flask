""" 
学んだこと
・Flaskの導入、使い方
    →render_template：index.htmlにデータを渡す処理
・Jinja2
    →HTMLテンプレート内でPythonのデータを受け取り、表示する機能 「デリミタ」という「{{}}」二重括弧を使う
・Flask-SQLAlchemy
    →
"""

from flask import Flask, render_template, request, redirect # flaskのライブラリからFlaskというクラスをインポートする
from flask_sqlalchemy import SQLAlchemy  #データベース接続に必要なSQLaLchemyをインポート
from datetime import datetime
import os

# アプリケーションオブジェクトを作成する
# __name__は実行中のモジュール名(今回の場合はweb_app)
web_app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))

# データベース設定
# Flaskアプリの設定変数(config)に値を設定する
web_app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

# SQLAlchemyを通じて、データベースのやり取りに必要なオブジェクト(db)を作成
db = SQLAlchemy(web_app)

# このコードは、データベースに情報を保存するための「設計図」を作る部分でデータモデルと呼ぶ
# db.Modelを継承して、ToDoというクラスを定義する　※de.Modelがないとデータベースとやり取りができない
class Todo(db.Model):
    # データ項目(カラム=列)の定義　ToDoクラスの中に書かれている1つ1つの行は、データベースにおける「列(カラム)」、つまり「どのような情報を保存するか」を定義する
    # 主キー(データを一意に識別するための通し番号)　Integer=整数、primary_key=True:主キーという意味。
    id = db.Column(db.Integer, primary_key=True)
    # タスクの本文(文字列で最大200文字まで)　nullable=False:項目を空欄にしてはいけないという意味。
    content = db.Column(db.String(200), nullable=False)
    # 完了フラグ(Boolean型:TrueかFalse)　default=False:最初は、まだ完了していないという意味
    is_completed = db.Column(db.Boolean, default=False)
    # 作成日時　default=datetime.utcnow:タスクがつくらたその瞬間の日時を自動で記録する
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 管理画面などで表示される際にわかりやすいように設定 
    # def __repr__(self): pythonの管理画面やログで、このステータスを見たときに「どのように表示するか」を決めるための特別な関数
    # return '<ToDo %r>' % self.id: 「ToDo 1」「ToDo 25」のようにタスク名と主キー(ID)だけをシンプルに表示するように設定している。アプリの動作に必要ないが、データを確認する際に役だつ
    def __repr__(self):
        return '<ToDo %r>' % self.id



# URLルート(/)にアクセスがあったときに実行される関数を定義する GETメソッド(表示用)
@web_app.route('/', methods=['GET'])
def index():
    # データベースから全てのToDo項目を読み込む
    todos = Todo.query.order_by(Todo.created_at.desc()).all()

    # 複数のデータをテンプレートに渡す
    return render_template(
        'index.html', 
        title="シンプル ToDoリスト",
        todos=todos
    )

# GET:情報を受け取る(データを表示する)ブラウザでURLにアクセスしたとき、ページの読み込み。
# POST:情報を送信する(データを作成・更新する)フォームに内容を入力して「送信」「追加」ボタンを押したとき。
@web_app.route('/create', methods=['GET', 'POST']) 
def create():
    # ユーザーがフォーム(POSTメソッド)でアクセスした場合の処理
    if request.method == 'POST':
        # フォームから送られてきた「content」という名前を取り出す
        content = request.form['content']
        # 取り出したデータを使って、新しいTodoオブジェクト(データの実体)を作成する
        new_todo = Todo(content=content)
        #　データベースに追加する(ステージング)
        db.session.add(new_todo)
        # データベース確定させる(コミット)
        db.session.commit()
        # 処理が終わったらトップページに戻る
        return redirect('/')

    # 処理後、トップページに移動する
    return redirect('/')

# タスクIDを受け取り、削除処理を行う
@web_app.route('/delete/<int:id>')
def delete(id):
    # IDに該当するタスクを検索し、見つからない場合は自動的に404ページを表示する
    todo_to_delete = db.get_or_404(Todo, id)

    # データベースからタスクを削除する
    db.session.delete(todo_to_delete)

    # データベースへの変更を確定させる
    db.session.commit()

    # 処理後、トップページに移動する
    return redirect('/')


# このファイルが直接実行された場合にサーバーを起動する
if __name__ == '__main__':
    # サーバー起動前にデータベースを初期化する
    # アプリケーションコンテキストの有効化:Flaskがデータベース操作を安全に行える環境を整える
    with web_app.app_context():
        # メモリ上にテーブルを構築(作成)
        db.create_all()

    # デバッグモードをTrueに設定すると、コードを修正したときに自動でサーバーが再起動する
    web_app.run(debug=True)


""" 
フロー
「サーバー起動時の準備」と「ユーザーの操作ごとの処理」
・サーバーが立ち上がり、ユーザーからのアクセスを待機するまでの流れ
1.アプリケーションの初期化
web_app = Flask(__name__):Flaskアプリケーション(Webアプリの本体)を準備

2.DB設定の適用

3.DB接続オブジェクトの作成

4.アプリケーションコンテキストの有効化

5.テーブルの作成

6.サーバーの起動


"""
