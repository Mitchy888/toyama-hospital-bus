\# バスで病院へ行こう！富山市の路線バス通院アクセス検索アプリ



\## 概要



富山市の路線バスGTFSデータを活用し、富山駅と市内9病院を結ぶ通院アクセスを検索できるWebアプリです。



病院を選択すると、富山駅から病院への「行き」と、病院から富山駅への「帰り」の時刻表を表示します。平日と土日祝の切り替えにも対応しています。



アーバンデータチャレンジ2026への提出用デモとして制作しました。



\## アプリ



\*\*Streamlit Cloud\*\*



https://toyama-hospital-bus.streamlit.app/



\## 主な機能



\- 富山市内9病院から目的地を選択

\- 富山駅と病院を結ぶ路線バスの時刻表を表示

\- 「行き」「帰り」の両方向に対応

\- 平日・土日祝の切り替え

\- 病院に関連する複数の停留所を考慮



\## 使用データ



\- データ：富山地方鉄道 路線バスGTFSデータ

\- データ提供元：\[GTFSデータリポジトリ](https://gtfs-data.jp/search?pref=富山県\&target\_feed=chitetsu\*chitetsubus)

\- ライセンス：CC0 1.0



\## 使用技術



\- Python 3.11

\- Streamlit

\- pandas

\- requests



\## 実行方法



必要なライブラリをインストールします。



```bash

pip install -r requirements.txt

```



アプリを起動します。



```bash

python -m streamlit run app.py

```



\## リポジトリ構成



```text

toyama-hospital-bus/

├── app.py

├── requirements.txt

└── README.md

```

