# TennisDatabase (Eclipse / Tomcat WebApp)

このリポジトリは、以下2つの Eclipse プロジェクトで構成されています。

- `TennisDatabase` : Webアプリ本体（JSP/Servlet）
- `UtilComponents` : 共通ユーティリティ（DB接続/JFreeChart など）

## 必要な準備（重要）
本リポジトリは **公開リポジトリ** のため、依存JAR（バイナリ）を同梱していません。  
動作/ビルドには、下記のJARを **手元で配置** してください。

- Oracle JDBC: `ojdbc6.jar`
- JFreeChart: `jfreechart-1.0.19.jar`
- JCommon: `jcommon-1.0.23.jar`

配置手順は `docs/README-dependencies.md` を参照してください。

## 動作環境（目安）
- Eclipse IDE for Enterprise Java and Web Developers
- JDK: 11（※元はJava8想定だが、現状はJDK11で確認）
- Tomcat: 8.5.x

## 起動確認（概要）
1. Eclipse にプロジェクトを Import（Existing Projects into Workspace）
2. Tomcat 8.5 を Servers に登録
3. `TennisDatabase` を Tomcat に Add and Remove
4. 起動後、以下へアクセス  
   - `http://localhost:8080/TennisDatabase/`
