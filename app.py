
import streamlit as st
import pandas as pd
import requests
import zipfile
from io import BytesIO


# --------------------------------------------------
# 1. ページ設定
# --------------------------------------------------

st.set_page_config(
    page_title="バスで病院へ行こう！",
    page_icon="🚌",
    layout="wide"
)


# --------------------------------------------------
# 2. タイトル・説明・データ出典
# --------------------------------------------------

st.title("🚌 バスで病院へ行こう！")
st.subheader("富山市の路線バス通院アクセス検索アプリ")

st.info("アーバンデータチャレンジ2026提出用のデモです")

st.write(
    "富山駅南口から市内の病院へ行くバスの時刻表を検索できます。"
)

st.markdown("---")

st.caption(
    "データ出典："
    "[富山地方鉄道バス GTFSデータ]"
    "(https://gtfs-data.jp/search?pref=富山県&target_feed=chitetsu*chitetsubus)"
)

st.caption("データライセンス：CC0 1.0")


# --------------------------------------------------
# 3. GTFSデータの取得・読み込み
# --------------------------------------------------

@st.cache_data
def load_gtfs():

    feed_url = (
        "https://api.gtfs-data.jp/v2/organizations/"
        "chitetsu/feeds/chitetsubus/files/feed.zip?rid=current"
    )

    response = requests.get(feed_url, timeout=60)
    response.raise_for_status()

    with zipfile.ZipFile(BytesIO(response.content)) as z:

        stops = pd.read_csv(
            z.open("stops.txt"),
            dtype={"stop_id": str}
        )

        stop_times = pd.read_csv(
            z.open("stop_times.txt"),
            dtype={
                "trip_id": str,
                "stop_id": str
            }
        )

        trips = pd.read_csv(
            z.open("trips.txt"),
            dtype={
                "trip_id": str,
                "route_id": str,
                "service_id": str
            }
        )

        calendar = pd.read_csv(
            z.open("calendar.txt"),
            dtype={"service_id": str}
        )

        routes = pd.read_csv(
            z.open("routes.txt"),
            dtype={"route_id": str}
        )

    return stops, stop_times, trips, calendar, routes


try:
    stops, stop_times, trips, calendar, routes = load_gtfs()

    st.success("GTFSデータの取得・読み込みに成功しました。")

except Exception as e:
    st.error("GTFSデータの取得・読み込みに失敗しました。")
    st.exception(e)
    st.stop()


# --------------------------------------------------
# 4. 富山駅南口の停留所ID
# --------------------------------------------------

toyama_station_stops = [
    "101_01",
    "101_03",
    "101_04",
    "101_05",
    "101_06",
    "101_07",
    "101_08",
    "101_11"
]


station_bay_mapping = {
    "101_01": "1番",
    "101_03": "3番",
    "101_04": "4番",
    "101_05": "5番",
    "101_06": "6番",
    "101_07": "7番",
    "101_08": "8番",
    "101_11": "CiC横"
}


# --------------------------------------------------
# 5. 病院停留所IDと病院名の対応関係
# --------------------------------------------------

hospital_stop_ids = [
    "308_01",
    "308_02",
    "360_01",
    "500_01",
    "841_01",
    "875_01",
    "875_02",
    "880_01",
    "890_01",
    "3456_01",
    "3456_02",
    "3699_01",
    "3826_01",
    "3826_02",
    "3946_01",
    "3948_01",
    "3400_01",
    "3400_02"
]


hospital_group_mapping = {
    "中央病院": "中央病院",
    "国立富山病院": "国立富山病院",
    "国立富山病院口": "国立富山病院",
    "富山まちなか病院前": "富山まちなか病院",
    "富山大学附属病院": "富山大学附属病院",
    "附属病院南口": "富山大学附属病院",
    "富山市民病院": "富山市民病院",
    "富山市民病院前": "富山市民病院",
    "富山市民病院口": "富山市民病院",
    "富山赤十字病院": "富山赤十字病院",
    "流杉病院": "流杉病院",
    "済生会病院": "済生会病院",
    "谷野呉山病院前": "谷野呉山病院"
}


hospital_names = [
    "中央病院",
    "国立富山病院",
    "富山まちなか病院",
    "富山大学附属病院",
    "富山市民病院",
    "富山赤十字病院",
    "流杉病院",
    "済生会病院",
    "谷野呉山病院"
]


# --------------------------------------------------
# 6. GTFSから対象停留所を抽出
# --------------------------------------------------

station_stops = stops[
    stops["stop_id"].isin(toyama_station_stops)
].copy()

hospital_stop_master = stops[
    stops["stop_id"].isin(hospital_stop_ids)
].copy()

hospital_stop_master["病院名"] = (
    hospital_stop_master["stop_name"]
    .map(hospital_group_mapping)
)


# --------------------------------------------------
# 7. 対象停留所の確認
# --------------------------------------------------

st.markdown("---")
st.subheader("対象停留所の確認")

missing_station_ids = sorted(
    set(toyama_station_stops)
    - set(station_stops["stop_id"])
)

missing_hospital_ids = sorted(
    set(hospital_stop_ids)
    - set(hospital_stop_master["stop_id"])
)

if missing_station_ids or missing_hospital_ids:

    st.error("指定した停留所IDの一部がGTFSデータに見つかりません。")

    if missing_station_ids:
        st.write("見つからない駅前停留所ID：", missing_station_ids)

    if missing_hospital_ids:
        st.write("見つからない病院停留所ID：", missing_hospital_ids)

    st.stop()


st.success("富山駅南口8か所、病院18か所を確認しました。")


# --------------------------------------------------
# 8. 病院選択
# --------------------------------------------------

st.markdown("---")
st.subheader("病院を選択してください")

selected_hospital = st.selectbox(
    "病院名",
    hospital_names
)


# --------------------------------------------------
# 9. 選択した病院の停留所を表示
# --------------------------------------------------

selected_hospital_stops = hospital_stop_master[
    hospital_stop_master["病院名"] == selected_hospital
].copy()

st.write(f"**{selected_hospital} の対象停留所**")

hospital_display = selected_hospital_stops[
    ["stop_id", "stop_name"]
].rename(
    columns={
        "stop_id": "停留所ID",
        "stop_name": "停留所名"
    }
)

hospital_display = hospital_display.reset_index(drop=True)

st.table(hospital_display.style.hide(axis="index"))


# --------------------------------------------------
# 10. 富山駅南口の停留所確認
# --------------------------------------------------

with st.expander("富山駅南口の対象停留所を確認"):

    station_display = station_stops[
        ["stop_id", "stop_name"]
    ].copy()

    station_display["乗り場"] = (
        station_display["stop_id"]
        .map(station_bay_mapping)
    )

    station_display = station_display[
        ["乗り場", "stop_id", "stop_name"]
    ].rename(
        columns={
            "stop_id": "停留所ID",
            "stop_name": "停留所名"
        }
    )

    station_display = station_display.reset_index(drop=True)

    st.table(station_display.style.hide(axis="index"))


# --------------------------------------------------
# 11. 平日・土日祝の選択
# --------------------------------------------------

st.markdown("---")
st.header(f"{selected_hospital} のバス時刻表")

selected_service = st.radio(
    "運行日",
    ["平日", "土日祝"],
    horizontal=True
)


# --------------------------------------------------
# 12. 運行日のservice_idを取得
# --------------------------------------------------

calendar_work = calendar.copy()

weekday_columns = [
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday"
]

weekend_columns = [
    "saturday",
    "sunday"
]

for col in weekday_columns + weekend_columns:
    calendar_work[col] = pd.to_numeric(
        calendar_work[col],
        errors="coerce"
    ).fillna(0)

if selected_service == "平日":

    service_condition = (
        (calendar_work[weekday_columns] == 1).all(axis=1)
        & (calendar_work[weekend_columns] == 0).all(axis=1)
    )

else:

    service_condition = (
        (calendar_work[weekday_columns] == 0).all(axis=1)
        & (calendar_work[weekend_columns] == 1).all(axis=1)
    )

selected_service_ids = calendar_work.loc[
    service_condition,
    "service_id"
].tolist()


if not selected_service_ids:
    st.warning("選択した運行日のservice_idが見つかりません。")
    st.stop()


# --------------------------------------------------
# 13. 選択した運行日の便を抽出
# --------------------------------------------------

selected_trips = trips[
    trips["service_id"].isin(selected_service_ids)
].copy()

if selected_trips.empty:
    st.warning("選択した運行日の便が見つかりません。")
    st.stop()


selected_stop_times = stop_times.merge(
    selected_trips[["trip_id", "service_id"]],
    on="trip_id",
    how="inner"
)

selected_stop_times["stop_sequence"] = pd.to_numeric(
    selected_stop_times["stop_sequence"],
    errors="coerce"
)

selected_stop_times["pickup_type"] = pd.to_numeric(
    selected_stop_times["pickup_type"],
    errors="coerce"
).fillna(0).astype(int)

selected_stop_times["drop_off_type"] = pd.to_numeric(
    selected_stop_times["drop_off_type"],
    errors="coerce"
).fillna(0).astype(int)


# --------------------------------------------------
# 14. 富山駅南口の停留所時刻
# --------------------------------------------------

station_events = selected_stop_times[
    selected_stop_times["stop_id"].isin(toyama_station_stops)
].copy()

station_events = station_events[
    [
        "trip_id",
        "stop_id",
        "stop_sequence",
        "departure_time",
        "arrival_time",
        "pickup_type",
        "drop_off_type"
    ]
].rename(
    columns={
        "stop_id": "駅前stop_id",
        "stop_sequence": "駅前stop_sequence",
        "departure_time": "駅前出発時刻",
        "arrival_time": "駅前到着時刻",
        "pickup_type": "駅前乗車設定",
        "drop_off_type": "駅前降車設定"
    }
)

station_events["駅前乗り場"] = (
    station_events["駅前stop_id"]
    .map(station_bay_mapping)
)


# --------------------------------------------------
# 15. 選択した病院の停留所時刻
# --------------------------------------------------

hospital_events = selected_stop_times.merge(
    hospital_stop_master[
        ["stop_id", "stop_name", "病院名"]
    ],
    on="stop_id",
    how="inner"
)

hospital_events = hospital_events[
    hospital_events["病院名"] == selected_hospital
].copy()

hospital_events = hospital_events[
    [
        "trip_id",
        "stop_id",
        "stop_name",
        "病院名",
        "stop_sequence",
        "arrival_time",
        "departure_time",
        "pickup_type",
        "drop_off_type"
    ]
].rename(
    columns={
        "stop_id": "病院stop_id",
        "stop_name": "病院停留所名",
        "stop_sequence": "病院stop_sequence",
        "arrival_time": "病院到着時刻",
        "departure_time": "病院出発時刻",
        "pickup_type": "病院乗車設定",
        "drop_off_type": "病院降車設定"
    }
)


# --------------------------------------------------
# 16. 駅前と病院の停留所を結合
# --------------------------------------------------

station_hospital_pairs = station_events.merge(
    hospital_events,
    on="trip_id",
    how="inner"
)


# --------------------------------------------------
# 17. 行き・帰りの候補を抽出
# --------------------------------------------------

# 行き：
# 駅前が病院より前
# 駅前で乗車可能
# 病院で降車可能

outbound_candidates = station_hospital_pairs[
    (
        station_hospital_pairs["駅前stop_sequence"]
        < station_hospital_pairs["病院stop_sequence"]
    )
    & (station_hospital_pairs["駅前乗車設定"] == 0)
    & (station_hospital_pairs["病院降車設定"] == 0)
].copy()


# 帰り：
# 病院が駅前より前
# 病院で乗車可能
# 駅前で降車可能

return_candidates = station_hospital_pairs[
    (
        station_hospital_pairs["病院stop_sequence"]
        < station_hospital_pairs["駅前stop_sequence"]
    )
    & (station_hospital_pairs["病院乗車設定"] == 0)
    & (station_hospital_pairs["駅前降車設定"] == 0)
].copy()


# --------------------------------------------------
# 18. 行き：病院停留所ごとに最も近い駅前を選択
# --------------------------------------------------

outbound_selected = (
    outbound_candidates
    .sort_values("駅前stop_sequence")
    .groupby(
        ["trip_id", "病院stop_id"],
        group_keys=False
    )
    .tail(1)
    .copy()
)


# --------------------------------------------------
# 19. 帰り：病院停留所ごとに最も近い駅前を選択
# --------------------------------------------------

return_selected = (
    return_candidates
    .sort_values("駅前stop_sequence")
    .groupby(
        ["trip_id", "病院stop_id"],
        group_keys=False
    )
    .head(1)
    .copy()
)


# --------------------------------------------------
# 20. 病院の停留所名一覧
# --------------------------------------------------

hospital_stop_names = (
    selected_hospital_stops["stop_name"]
    .drop_duplicates()
    .tolist()
)


# --------------------------------------------------
# 21. 行きの時刻表を作成
# --------------------------------------------------

if outbound_selected.empty:

    outbound_display = pd.DataFrame(
        columns=["駅前乗り場", "駅前出発時刻"]
        + hospital_stop_names
    )

else:

    # 1便につき1行の基本情報
    outbound_base = (
        outbound_selected
        .sort_values("病院stop_sequence")
        .drop_duplicates(
            ["trip_id", "病院名"],
            keep="first"
        )
        [
            [
                "trip_id",
                "病院名",
                "駅前stop_id",
                "駅前乗り場",
                "駅前出発時刻"
            ]
        ]
        .copy()
    )

    # 病院停留所ごとの到着時刻
    outbound_times = outbound_selected[
        [
            "trip_id",
            "病院名",
            "病院停留所名",
            "病院到着時刻"
        ]
    ].copy()

    outbound_times["病院到着時刻"] = (
        outbound_times["病院到着時刻"]
        .astype("string")
        .str.slice(0, 5)
    )

    outbound_pivot = outbound_times.pivot_table(
        index=["trip_id", "病院名"],
        columns="病院停留所名",
        values="病院到着時刻",
        aggfunc="first"
    ).reset_index()

    outbound_timetable = outbound_base.merge(
        outbound_pivot,
        on=["trip_id", "病院名"],
        how="left"
    )

    # 表示する列だけを選択
    for name in hospital_stop_names:
        if name not in outbound_timetable.columns:
            outbound_timetable[name] = ""

    outbound_timetable["駅前出発時刻"] = (
        outbound_timetable["駅前出発時刻"]
        .astype("string")
        .str.slice(0, 5)
    )

    outbound_display = outbound_timetable[
        ["駅前乗り場", "駅前出発時刻"]
        + hospital_stop_names
    ].copy()

    outbound_display = outbound_display.fillna("")

    outbound_display = outbound_display.sort_values(
        "駅前出発時刻"
    ).reset_index(drop=True)


# --------------------------------------------------
# 22. 帰りの時刻表を作成
# --------------------------------------------------

if return_selected.empty:

    return_display = pd.DataFrame(
        columns=hospital_stop_names
        + ["駅前降車場所", "駅前到着時刻"]
    )

else:

    # 1便につき1行の基本情報
    return_base = (
        return_selected
        .sort_values(
            "病院stop_sequence",
            ascending=False
        )
        .drop_duplicates(
            ["trip_id", "病院名"],
            keep="first"
        )
        [
            [
                "trip_id",
                "病院名",
                "駅前stop_id",
                "駅前到着時刻"
            ]
        ]
        .copy()
    )

    # 病院停留所ごとの出発時刻
    return_times = return_selected[
        [
            "trip_id",
            "病院名",
            "病院停留所名",
            "病院出発時刻"
        ]
    ].copy()

    return_times["病院出発時刻"] = (
        return_times["病院出発時刻"]
        .astype("string")
        .str.slice(0, 5)
    )

    return_pivot = return_times.pivot_table(
        index=["trip_id", "病院名"],
        columns="病院停留所名",
        values="病院出発時刻",
        aggfunc="first"
    ).reset_index()

    return_timetable = return_base.merge(
        return_pivot,
        on=["trip_id", "病院名"],
        how="left"
    )

    # 駅前の降車場所
    return_timetable["駅前降車場所"] = (
        return_timetable["駅前stop_id"]
        .map(station_bay_mapping)
    )

    # 表示する列だけを選択
    for name in hospital_stop_names:
        if name not in return_timetable.columns:
            return_timetable[name] = ""

    return_timetable["駅前到着時刻"] = (
        return_timetable["駅前到着時刻"]
        .astype("string")
        .str.slice(0, 5)
    )

    return_display = return_timetable[
        hospital_stop_names
        + ["駅前降車場所", "駅前到着時刻"]
    ].copy()

    return_display = return_display.fillna("")

    return_display = return_display.sort_values(
        "駅前到着時刻"
    ).reset_index(drop=True)


# --------------------------------------------------
# 23. 行きの時刻表を表示
# --------------------------------------------------

st.markdown("---")
st.subheader("行き：富山駅南口 → 病院")

if outbound_display.empty:

    st.info("この運行日の対象便はありません。")

else:

    st.write(f"対象便数：{len(outbound_display)}便")
    st.table(outbound_display)


# --------------------------------------------------
# 24. 帰りの時刻表を表示
# --------------------------------------------------

st.markdown("---")
st.subheader("帰り：病院 → 富山駅南口")

if return_display.empty:

    st.info("この運行日の対象便はありません。")

else:

    st.write(f"対象便数：{len(return_display)}便")
    st.table(return_display)
