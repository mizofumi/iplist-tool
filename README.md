# iplist-tool

APNICのdelegatedファイルから各国のIPv4割当をCIDR形式に変換して出力するPythonスクリプトです。

## 機能

- APNICのdelegatedファイルを自動取得またはローカルファイルから読み込み
- 指定した国（デフォルト: JP）のIPv4割当をCIDR形式で出力
- 重複除去オプション
- 指定したIPv4アドレスがどのCIDRに含まれているかをチェック

## 必要条件

- Python 3.x

## インストール

このスクリプトは単一のPythonファイルなので、ダウンロードして実行可能です。

```bash
git clone <リポジトリURL>
cd iplist-tool
```

## 使用方法

### CIDRリストの出力

```bash
python3 iplist.py
```

### USのCIDRリストの出力

```bash
python3 iplist.py -c US
```

### ローカルファイルを使用

```bash
python3 iplist.py -f delegated-apnic-latest
```

### 重複除去して出力

```bash
python3 iplist.py --unique > jp_cidrs.txt
```

### IPアドレスのチェック

```bash
python3 iplist.py -i 1.2.3.4
1.2.3.4: NOT FOUND
```

複数のIPをチェックする場合:

```bash
python3 iplist.py -i 1.2.3.4 -i 5.6.7.8
1.2.3.4: NOT FOUND
5.6.7.8: NOT FOUND
```

www.yahoo.co.jpのIPをチェックする場合

```bash
python3 iplist.py -i $(dig +short www.yahoo.co.jp | grep -v '\.$')
182.22.28.252: FOUND in 1 network(s)
182.22.0.0/17
```

出力結果を `permit=<IP/CIDR>` にする場合

```bash
python3 iplist.py | xargs -I% echo "permit="%
```

### オプション

- `-f, --file FILE`: ローカルのdelegated-apnic-latestファイルを使用
- `-c, --country CODE`: 国コードを指定（デフォルト: JP）
- `--unique`: 重複を除去して出力
- `-i, --check-ip IP`: 指定したIPv4がCIDRに含まれているかをチェック（複数回指定可）

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。