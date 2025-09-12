# main.py
import argparse
import time
import os
import datetime

from pmd_report import run_pmd, parse_report, generate_html


def main():
    parser = argparse.ArgumentParser(description="Run PMD analysis and generate report")

    parser.add_argument("--pmd_bin", required=True, default="/Users/mac/code/check/pmd-bin-7.16.0/bin/pmd",
                        help="Path to PMD executable")
    parser.add_argument("--source_dir", required=True, default="/Users/mac/code/ffff-app-api",
                        help="Source code directory to scan")
    parser.add_argument("--ruleset", required=True, default="rules/quickstart_new.xml", help="PMD ruleset file")
    parser.add_argument("--code_branch", default="main", help="Code branch name (default: main)")
    parser.add_argument("--report_path", default="report.xml", help="Path to save XML report")
    parser.add_argument("--html_path", default="report.html", help="Path to save HTML report")

    args = parser.parse_args()

    # ====== Step 1: Run PMD ======
    start_time = time.time()
    run_pmd(
        pmd_bin=args.pmd_bin,
        source_dir=args.source_dir,
        ruleset=args.ruleset,
        report_path=args.report_path,
    )
    elapsed = time.time() - start_time
    elapsed_str = f"{elapsed:.2f}"
    print(f"✅ PMD 执行耗时: {elapsed_str} 秒")

    # ====== Step 2: Parse XML ======
    issues, rule_counter, file_counter = parse_report(args.report_path)
    print(f"✅ 共解析出 {len(issues)} 个违规")

    # ====== Step 3: Generate HTML ======
    generate_html(
        ruleset=args.ruleset,
        code_branch=args.code_branch,
        issues=issues,
        rule_counter=rule_counter,
        file_counter=file_counter,
        elapsed=elapsed_str,
        output=args.html_path,
    )
    print(f"✅ HTML 报告已生成: {args.html_path}")


if __name__ == "__main__":
    main()
