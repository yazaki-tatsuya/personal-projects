# 依存JARの配置手順（公開リポジトリ向け）

本リポジトリは公開リポジトリのため、以下の依存JARは同梱していません。
各自で入手して配置してください。

## 対象JAR
- `ojdbc6.jar`（Oracle JDBC Driver）
- `jfreechart-1.0.19.jar`（グラフ描画ライブラリ）
- `jcommon-1.0.23.jar`（JFreeChartが依存する共通ライブラリ）

## 配置先
Eclipse の `UtilComponents` プロジェクト配下に `lib/` フォルダを用意し、そこへ配置します。

例：
- `UtilComponents/lib/ojdbc6.jar`
- `UtilComponents/lib/jfreechart-1.0.19.jar`
- `UtilComponents/lib/jcommon-1.0.23.jar`

※ `UtilComponents/lib/` は .gitignore 対象（JARはコミットしない）想定です。

## Eclipseへの反映手順（重要：Add External JARs は使わない）
1. Eclipseで `UtilComponents` を右クリック → **Properties**
2. **Java Build Path** → **Libraries** タブ
3. **Add JARs...** を選択（※ External ではなく JARs）
4. `UtilComponents/lib/` 配下のJARを選択して追加
5. Apply and Close
6. `TennisDatabase` 側のビルドエラーが残る場合は、Project → Clean を実行

## どの機能で使っているか（簡単）
- `ojdbc6.jar`：Oracle DB接続（UtilComponents のDB接続ユーティリティ）
- `jfreechart / jcommon`：グラフ描画（ランキングなどの可視化）
