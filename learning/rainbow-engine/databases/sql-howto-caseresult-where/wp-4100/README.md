# SQLでCASE文の結果をWHERE句に指定する方法およびコスト面の考察

[出典](https://rainbow-engine.com/sql-howto-caseresult-where/)

初回公開日時 2019-09-16T12:54:40+09:00。

掲載位置を照合した学習用資料。実行・配備の対象外。

SELECTだけを収録。合成のEMP・DEPTで確認する。NG例には別名スコープと閾値境界の差を注記。空の分類・NULLを含む場合にUNION版と集約版は同じ結果を保証しない。性能値・実データは収録外。

- [block-01-lines-001-014.txt](block-01-lines-001-014.txt)　掲載ブロック 1、行 1–14。
- [block-02-lines-001-018.txt](block-02-lines-001-018.txt)　掲載ブロック 2、行 1–18。
- [block-03-lines-001-022.txt](block-03-lines-001-022.txt)　掲載ブロック 3、行 1–22。
- [block-04-lines-001-017.txt](block-04-lines-001-017.txt)　掲載ブロック 4、行 1–17。
