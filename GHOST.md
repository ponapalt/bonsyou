# GHOST.md

このゴーストに固有の情報です。AI エージェントは、作業の前に、`ukagaka-developer` スキルの指示（`AGENTS.md` のスタブが案内します）とあわせて読みます。
作者が自由に書き換えるファイルで、スキルの更新で上書きされることはありません。

## このゴーストについて

- 名前: 梵鐘/MMOBPG（install.txt の `directory` は `bonsyou`）
- キャラクター: `\0` 梵鐘、`\1` 撞木
- 作者: SSP BUGTRAQ（2011 年末公開）
- 配布先・ネットワーク更新の URL: https://ponapalt.github.io/bonsyou/ （GitHub Pages。nar は GitHub Releases の `latest`）
- 元にしたテンプレート: YAYA ゴーストテンプレート（紺野ややめ）。辞書の `AYATEMPLATE.*` は、そのテンプレート由来の共通処理
- SHIORI: YAYA 6（`yaya.dll` 6.8.6.0 = Tc608-6）。辞書の文字コードは UTF-8（`descript.txt` と `readme.txt` と `install.txt` だけ Shift_JIS）
- YAYA の仕様書: https://yaya-shiori.github.io/yaya-docs/

もともと SVN（`svn://svn.shillest.net/bonsyou/trunk`、r6 以降の作業コピー）で管理していたものを、GitHub に移した。

## ライセンス

- 辞書、シェル: NYSL / パブリックドメイン（`readme.txt`）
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

## キャラクターとサーフェス

| スコープ | キャラクター | 使えるサーフェス |
|---|---|---|
| `\0` | 梵鐘 | 0 |
| `\1` | 撞木 | 10（通常）、11（右移動）、12（左移動）、そのほか撞く動作のアニメーション（`surfaces.txt`） |

サーフェス番号と表情名は `shell/master/surfacetable.txt`、アニメーションと当たり判定は `shell/master/surfaces.txt`。

## トークの書き方

固定のトークはなく、撞く動作（`\![sound,play,bonsyou.wav]` と撞木の移動）と、メニューの説明文だけで構成されている。

## 独自のルール

- システム辞書（`ghost/master/dic/system/`）を直接編集しない。
- `descript.txt`、`readme.txt`、`install.txt` は Shift_JIS のまま。文字コードを変えない。
