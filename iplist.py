#!/usr/bin/env python3
"""
APNIC の delegation ファイルから日本 (JP) の IPv4 割当を CIDR に変換して出力するスクリプト。

追加機能:
  -i/--check-ip IP    指定した IPv4 が出力される CIDR の中に含まれているかをチェック（複数回指定可）

使い方例:
  python3 jp_ipv4_cidrs.py                # JP の CIDR を出力
  python3 jp_ipv4_cidrs.py -f delegated-apnic-latest
  python3 jp_ipv4_cidrs.py --unique > jp_cidrs.txt
  python3 jp_ipv4_cidrs.py -i 1.2.3.4     # 指定 IP がどの CIDR に含まれるかを表示
  python3 jp_ipv4_cidrs.py -i 1.2.3.4 -i 5.6.7.8
"""
import argparse
import ipaddress
import sys
try:
    # Python 3
    from urllib.request import urlopen
except Exception:
    from urllib2 import urlopen

APNIC_URL = "https://ftp.apnic.net/stats/apnic/delegated-apnic-latest"

def parse_delegated_lines(lines, country="JP"):
    """
    delegated ファイルの各行から country の ipv4 エントリを抽出し、
    (start_ip_str, count_int) のタプルを返すジェネレータ。
    """
    for raw in lines:
        line = raw.decode('utf-8', errors='ignore').strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split('|')
        # フォーマット: registry|cc|type|start|value|date|status[|extensions]
        if len(parts) < 7:
            continue
        _, cc, rtype, start, value = parts[0], parts[1], parts[2], parts[3], parts[4]
        if cc.upper() != country.upper():
            continue
        if rtype.lower() != 'ipv4':
            continue
        try:
            count = int(value)
        except Exception:
            continue
        yield start, count

def ranges_to_cidrs(start_ip_str, count):
    """
    start IP とカウントから end IP を計算し、CIDR のリストを返す。
    ipaddress.summarize_address_range を利用。
    """
    start_ip = ipaddress.IPv4Address(start_ip_str)
    end_int = int(start_ip) + count - 1
    end_ip = ipaddress.IPv4Address(end_int)
    networks = list(ipaddress.summarize_address_range(start_ip, end_ip))
    return networks

def main():
    p = argparse.ArgumentParser(description="APNIC delegated から JP の IPv4 を抽出して CIDR 出力")
    p.add_argument("--file", "-f", help="ローカルの delegated-apnic-latest ファイルを使用する（指定がなければ APNIC から取得）")
    p.add_argument("--country", "-c", default="JP", help="国コード（デフォルト: JP）")
    p.add_argument("--unique", action="store_true", help="重複を除去して出力")
    p.add_argument("-i", "--check-ip", dest="check_ips", action="append",
                   help="指定した IPv4 が CIDR に含まれているかをチェック（複数指定可）")
    args = p.parse_args()

    if args.file:
        try:
            fh = open(args.file, "rb")
            lines = fh.readlines()
            fh.close()
        except Exception as e:
            print("ファイルを開けませんでした:", e, file=sys.stderr)
            sys.exit(1)
    else:
        try:
            resp = urlopen(APNIC_URL, timeout=30)
            lines = resp.readlines()
        except Exception as e:
            print("APNIC ファイルの取得に失敗しました:", e, file=sys.stderr)
            sys.exit(1)

    cidr_list = []
    for start, count in parse_delegated_lines(lines, country=args.country):
        try:
            nets = ranges_to_cidrs(start, count)
        except Exception as e:
            print(f"範囲の CIDR 変換に失敗: {start} / {count}: {e}", file=sys.stderr)
            continue
        for n in nets:
            cidr_list.append(str(n))

    if args.unique:
        # 安全のためソートして一意化
        def sort_key(s):
            ip_part, prefix = s.split('/')
            octets = tuple(int(x) for x in ip_part.split('.'))
            return octets + (int(prefix),)
        cidr_list = sorted(set(cidr_list), key=sort_key)

    # チェック IP オプションがある場合は、その IP がどの CIDR に含まれるかを表示する
    if args.check_ips:
        # ネットワークオブジェクトを準備
        try:
            networks = [ipaddress.IPv4Network(c) for c in cidr_list]
        except Exception as e:
            print("CIDR のパースに失敗しました:", e, file=sys.stderr)
            sys.exit(1)

        for ip_str in args.check_ips:
            ip_str = ip_str.strip()
            try:
                ip_obj = ipaddress.IPv4Address(ip_str)
            except Exception:
                print(f"{ip_str}: 無効な IPv4 アドレスです", file=sys.stderr)
                continue
            matches = [str(net) for net in networks if ip_obj in net]
            if matches:
                print(f"{ip_str}: FOUND in {len(matches)} network(s)")
                for m in matches:
                    print(m)
            else:
                print(f"{ip_str}: NOT FOUND")
        # check-ip 指定時は通常の CIDR 一覧も出すかどうかは用途によるため、ここでは両方を出さずにチェック結果だけ出力して終了します。
        return

    # 出力（通常は CIDR リストを出力）
    for c in cidr_list:
        print(c)

if __name__ == "__main__":
    main()
