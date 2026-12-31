# GHOST.md

このゴーストに固有の情報です。AI エージェントは、作業の前に、`ukagaka-developer` スキルの指示（`AGENTS.md` のスタブが案内します）とあわせて読みます。
作者が自由に書き換えるファイルで、スキルの更新で上書きされることはありません。

## このゴーストについて

- 名前: 梵鐘2.0/MMOBPG（install.txt の `directory` は `bonsyou`）
- キャラクター: `\0` 梵鐘、`\1` 撞木
- 作者: SSP BUGTRAQ & Claudia（2011 年末公開）
- 配布先・ネットワーク更新の URL: https://ponadocs.shillest.net/bonsyou/ （GitHub Pages。nar は GitHub Releases の `latest`）
- 元にしたテンプレート: YAYA ゴーストテンプレート（紺野ややめ）。辞書の `AYATEMPLATE.*` は、そのテンプレート由来の共通処理
- SHIORI: YAYA 6（`yaya.dll` 6.8.12.0 = Tc608-12）。テキストファイルの文字コードは、辞書も `descript.txt`、`install.txt`、`surfaces.txt`、`surfacetable.txt` も、すべて UTF-8（BOM なし、改行 LF。もとは Shift_JIS だったものを変換した）
- YAYA の仕様書: https://yaya-shiori.github.io/yaya-docs/

もともと SVN（`svn://svn.shillest.net/bonsyou/trunk`、r6 以降の作業コピー）で管理していたものを、GitHub に移した。

## ライセンス

- 辞書、シェル: NYSL / パブリックドメイン（`readme.md`）
- シェル `shell/master/` の絵は、Claude が書いた Python（`devtools/svg/`）が座標から描く SVG（メニューの画像と、着せ替え「昔の鐘」「昔の撞木」は除く）。鐘は、以前のシェルの元だった三井寺の弁慶の引き摺り鐘の写真（パブリックドメイン）をお手本にした。「昔の鐘」は、その写真を加工した以前のシェルの絵。文字は Noto Sans JP / Noto Serif JP（SIL OFL）の輪郭を変形したもの
- 鐘の音 `ghost/master/bonsyou.wav`: CC BY 2.1 JP（Jnn 様の滋賀県姨綺耶山長命寺の梵鐘を加工したもの）。NYSL / パブリックドメインではない。クレジットは `readme.md`、`OnMenu_About`、`site/index.html` の 3 か所にあり、消さない
- システム辞書（yaya-dic）: Public Domain（Unlicense）
- `yaya.dll`: 同梱の YAYA のライセンスに従う

## 辞書の構成

- 読み込む辞書（`ghost/master/yaya.txt`）: `system_config.txt`（システム辞書）、`yaya_tmpl_util.txt`、`yaya_all.txt`、`yaya_homeurl.txt`
- 緊急モード（`yaya_emerg.txt`）: `system_config.txt` と `yaya_homeurl.txt` と `yaya_emerg_dic.txt`
- システム辞書: `ghost/master/dic/system/`（[YAYA-shiori/yaya-dic](https://github.com/YAYA-shiori/yaya-dic) の git submodule。**編集しない**。更新は `scripts/update-shiori.ps1`。設定値は `yaya_base/config.dic` の初期値のまま）
- エラーメッセージ（`messagetxt/`）は yaya.dll に内蔵されているので、ゴーストには置かない

## イベントと辞書ファイルの対応

| ファイル | 主な中身 |
|---|---|
| `ghost/master/yaya_all.txt` | ゴースト本体のすべて。起動（`OnBoot` など）、撞く動作（`DoGong`、マウスジェスチャ、`OnSoundStop`）、メニュー（`OnMouseDoubleClick` と `OnMenu_*`）、自動モード（`OnSecondChange`） |
| `ghost/master/yaya_tmpl_util.txt` | テンプレート由来の共通処理（`AYATEMPLATE.*`、ランダムトーク、メニュー部品）。通常は触らない |
| `ghost/master/yaya_homeurl.txt` | `On_homeurl`（ネットワーク更新の基準位置。`descript.txt` の `homeurl` と同じ値にする） |
| `ghost/master/yaya_emerg_dic.txt` | 辞書エラー時の最小限の辞書 |

新しいイベントに反応させるときは `yaya_all.txt` に書く。

## 外部との通信

「今まで撞かれた数」は、`http://ms.shillest.net/resource/bonsyou_count.cgi` と `bonsyou_count.txt` を `\![execute,http-get,...]` で取得し、`ghost/master/var/` に保存して表示する（`yaya_all.txt` の `OnSoundStop` / `OnMenu_DispCount`）。`var/` は実行時に作られるもので、git には入れない。

## 実行時に作られるもの（コミットしない）

`ghost/master/yaya_variable.cfg`、`ghost/master/var/`、`ghost/master/profile/`、`shell/master/profile/`、`updates2.dau`、`updates.txt`、`*.nar`、`build/`。

## 配布（GitHub Actions）

- push のたびに `auto check`（辞書チェック）が動き、通ると `auto deploy` が `build/site/` を作って GitHub Pages に出し、nar を Releases（タグ `latest`）に置く。
- リポジトリの Settings > Pages > Source は **GitHub Actions** にする。
- 旧配布先（`http://ms.shillest.net/ghost/bonsyou/`）から更新している利用者は、新しい `homeurl` を知らない。旧配布先には、新しい `homeurl` を運ぶだけの凍結版 `updates2.dau` / `updates.txt` を置く（`references/workflows/pages.md` の「homeurl を移す」）。
- `delete.txt` は、旧構成のファイル（`ghost/master/system/*`、`yaya_config.txt`、`messagetxt/*`）を、更新で利用者の手元から消す。

## 紹介ページ

`site/index.html`（1 ページだけ）。`build-site.ps1` が Pages に載せる。nar と更新ファイルには入れない（`.narignore`）。

- 図（`site/img/`）は `python devtools/svg/site.py` が、シェルと同じ SVG から作る。鐘や撞木の絵を変えたら作り直す。
- 大晦日の深夜の、静かな中継の雰囲気。ライトモードは、日付が変わったあとの、灯りと初詣の人出の雰囲気（鐘楼は `belfry_new.svg`、雪のかわりに火の粉が昇る）。標準はダークで、OS の設定には従わない。右上の「年を越す」「年を戻す」で切り替える（ブラウザが覚える）。特定の番組の名前、ロゴ、曲は使わない。説明は最小限で、最後まで真面目な調子を崩さない（冗談を冗談と言わない）。
- 題字「つく鐘 なる鐘」（`site/img/daiji.svg`、ライトモードは `daiji_new.svg`、共有画像の `ogp.png`）は `devtools/svg/daiji.py` が筆の通り道から書く。縦書きの筆文字を二行ずらす作法だけを借りたもので、番組の題字の言葉や字形には寄せない。色違いの 2 枚にしてあるのは、CSS の mask だと `file://` で開いたときに CORS で表示されないため。
- 末尾の「制作・著作 GON」は架空の局のロゴ（`index.html` に直書きの SVG。O の中の点は撞座）。実在の放送局の名前やロゴの形には寄せない。
- しれっと入れてある仕掛け: 雪は終わりの手前で止まり、最後は空へ帰る（ダークモード）。年を越しても、来年の読み込みは 99% のまま。先頭の撞木は、目を離すと冷凍マグロに替わる。ページの中では説明しない。

## キャラクターとサーフェス

| スコープ | キャラクター | 使えるサーフェス |
|---|---|---|
| `\0` | 梵鐘 | 0（透明。鐘の絵は、着せ替え「鐘」の 1100〜1109 を重ねる） |
| `\1` | 撞木 | 10（通常）。透明で、撞木の絵は、着せ替え「撞木」を重ねる |

サーフェス番号と表情名は `shell/master/surfacetable.txt`、アニメーションは `shell/master/surfaces.txt`。

### シェルの作り直し

`shell/master/` の `surface*.png` と `surfaces.txt`、`.ukagaka/preview/`、`thumbnail.png` は、道具が作る。**手で直さず、`devtools/svg/` を直して作り直す。**

```
python devtools/svg/build.py
```

- 要るもの: Python に fonttools、Pillow、playwright。Chrome。Windows 11 の Noto Sans JP / Noto Serif JP（`C:/Windows/Fonts`）。
- `bell.py`（いつもの鐘）、`bells.py`（各地の鐘）、`rams.py`（撞木）、`photo.py`（昔のシェルの実写の鐘と撞木。元の絵は `devtools/svg/photo/`）、`effects.py`（エフェクトの絵）、`build.py`（書き出しと `surfaces.txt`）、`pen.py`（共通の道具）。SVG は `devtools/svg/out/` に残る。`devtools/` は nar と更新ファイルに入れない。
- 鐘は 200x300、撞木は 260x300 のまま変えない。辞書（`SurfaceWidth` など）と、撞木の先が鐘に当たる位置が、この大きさに合わせてある。
- `surfacetable.txt` は手で書く。番号を足したら、`__disabled` の一覧にも足す。

### 鐘の着せ替え

`surface0.png` は透明で、着せ替え「鐘」（`mustselect`。必ずどれか一つ）のパーツを重ねる。スクリプトは `\![bind,鐘,道成寺,1]`。メニューの「鐘を差し替える」（`OnMenu_Bell`）からも、SSP の着せ替えメニューからも選べ、切り替えると `OnDressupChanged` が一言説明を出す（`BellNote`）。

いつもの鐘、方広寺、平等院、知恩院、道成寺、聖徳大王神鐘、自由の鐘、ツァーリ・コロコル、釣鐘まんじゅう、昔の鐘（`animation30`〜`39`、画像 1100〜1109）。道成寺だけは炎が揺れる（`animation134`。`addid` で一緒に着く。`bind+always` は最初のコマが出るまで何も描かないので、鐘そのものは普通の `bind` で敷いておく）。

- 名前は `shell/master/descript.txt`、`yaya_all.txt` の `BellNames` と `BellNote`、`bells.py` の `BELLS` で合わせる（「昔の鐘」は `photo.py` の `BELL`）。種類を足すときは、「昔の鐘」の 1109 と `animation39` を動かさない。利用者の選んだ着せ替えとして SSP が覚えるので、あとから変えない。
- 鐘の左の縁は、高さ 206 のあたりで x=17〜24 に揃える（撞木の先が当たるところ）。
- 立ち絵が要る素材（`.ukagaka/preview/sakura.png` など）は、`surface0.png` ではなく `surface1100.png` から取る。

### 撞木の着せ替え

`surface10.png` も透明で、着せ替え「撞木」（`mustselect`、`kero.bindgroup40`〜`48`）を重ねる。いつもの撞木、冷凍マグロ、海老天、フランスパン、金属バット、ピコピコハンマー、猫の手、大根、昔の撞木。メニューは「撞木を差し替える」（`OnMenu_Ram`）。

- 絵は、縄（1000〜1015。11 コマを全種類で共用）と、撞くもの（1215、1235、…。1 種類 1 枚）に分かれていて、`element` で重ねたコマが 1200 + 20 × 種類。種類を足すときの絵は `rams.py` に 1 枚描けばよい。
- 「昔の撞木」だけは、縄ごと 1 枚に写った実写のコマ（1360〜1370）で、`element` を使わない。`photo.py` の `RAM` は `RAMS` の数から決まるので、`RAMS` に種類を足すと番号と並びがずれる。そのときは `RAM` を 8 に固定し、新しい種類を 9 から始める。
- 撞く動きは、種類ごとに `animation100`〜`108`。コマは `replace` で重ねる（透明なところも上書きするので、下の静止の絵が透けない）。
- どの動きを再生するかは、辞書が決める（`RamAnimation`）。今の撞木は `OnNotifyDressupInfo` で覚える（`RamName`）。名前と**並び**を、`descript.txt`、`RamNames`、`RamNote`、`rams.py` の `RAMS`（「昔の撞木」は `photo.py`）で合わせる。
- 金属バットのときは、2 回に 1 回、ホームラン（`\i[2051]`）になる（`EffectAnimation`）。

### エフェクト

撞くと `\i[2000]` が `\i[2001]`〜`\i[2151]` のどれかを選ぶ（くじの本数は `build.py` の `FX`。「ごーん゛」が 3 分の 1、残りは均等）。2231 だけはこのくじに入れず、辞書（`EffectAnimation`）が 23 回に 1 回選ぶ。くじの本数を変えたら、この 23 も合わせる。鐘の震えは `\i[200]`。

| 番号 | 中身 | 番号 | 中身 |
|---|---|---|---|
| 2001 | ごーん゛ | 2081 | 煩悩.exe は応答していません |
| 2011 | 涅槃状態!! | 2091 | 来年を読み込んでいます…（99% で振り出しに戻る。バーは 2092） |
| 2021 | SSR のカード枠 | 2101 | 実績解除「年末なのにひとりで鐘」 |
| 2031 | GREAT | 2111 | 成仏しました |
| 2041 | FATALITY | 2121 | MISS |
| 2051 | ホームラン | 2131 | 初日の出（フライング） |
| 2061 | フルコンボ!! | 2141 | 広告 |
| 2071 | 108煩悩退散! | 2151 | 108の煩悩を鐘のゴールにシュゥゥゥーッ!! 超!エキサイティン!! |
| 2231 | 鐘ASMR（音も左右に振る） | | |

絵は 1 枚ずつ（2091 は 2 枚、2151 は 13 枚）で、登場と退場は定義だけで作る。薄れて消えるものは `pattern` の `--alpha`（SSP 2.8.37 以降）、飛び出しは `element` の `--scaling`（SSP 2.8.73 以降）、読み込みのバーは `element` の `--clipping`。

カード、ホームラン、退散、煩悩.exe、実績、MISS、初日の出、広告は、薄れずに、動くか縮むかして退場する（`build.py` の `EXIT`。コマは 3021 以降）。2151 だけは、部品の絵（2151〜2157 と、パドルの 2220〜2225）を `element` で重ねたコマ（2160〜2211）を順に見せる。左右から来る煩悩の球を、2 本のパドルで穴へ叩き込む。動きは `build.py` の `shoot`。コマの数を変えたら `surfacetable.txt` も合わせる。

鐘ASMR（2231。部品は 2231〜2234、コマは 2240〜2254）は、`AsmrPan` が、鳴っている `bonsyou.wav` を `\![sound,option,...,--balance=]` で左右に振る（音のファイルは変えない）。振る時刻は、`AsmrPan` の `_keys` と `build.py` の `PAN` で合わせる。

**鐘の画像（200x300）の外に出るところは、`--clipping` で切る。** 座標も負にしない（SSP がサーフェスの余白を足してしまう）。

## バルーン

`balloon/bonsyou/`（名前は「梵鐘」）は、このゴーストだけが使える専用バルーン（SSP 2.9.54 以降。[仕様](https://ukatech.shillest.net/ukadoc-spec/manual_directory.html)）。ゴーストの nar とネットワーク更新にそのまま入るので、`install.txt` の項目も、バルーンの `homeurl` も要らない。標準のバルーンの指定がないので、自動でこれが標準になる。古い SSP では使われないだけで、共有のバルーンで動く。

- 画像は `python devtools/svg/balloon.py` が作る。`descript.txt`、`balloonk0s.txt`（`\1` の色）、`balloonc5s.txt` は手で書く（`balloonk2s.txt` は `balloonk0s.txt` の写しで、`balloon.py` が作る）。
- `\0`（青銅の枠と乳、撞座の透かし）も `\1`（縄の枠、木口の透かし）も、0 番が 200x215、2 番が 200x470。幅は鐘と同じで、本体の高さが 206 と 461、しっぽが下に 9。頭の真上に出す（`windowposition.x,center`）ので、シェルの `descript.txt` の `balloon.offsetx` / `offsety` は 0 のままにする。
- 入るのは全角 13 文字 x 10 行（2 番は 27 行）。選択肢は折り返さないので、印を除いて全角 12 文字までにする。
- 一覧や長い説明は、縦長の 2 番に出す。辞書では `\b[2,--fallback=0]` と書く（2 番のないバルーンでもエラーにならない）。27 行を超える説明文は `\![set,autoscroll,disable]` を付けて、頭から読めるようにする。

## トークの書き方

固定のトークはなく、撞く動作（`\![sound,play,bonsyou.wav]` と撞木の移動）と、メニューの説明文だけで構成されている。

## 独自のルール

（このゴーストの開発で、エージェントに守ってほしいこと。まだ書いていない）
