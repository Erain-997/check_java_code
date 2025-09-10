import json
import os
import subprocess
import time
import xml.etree.ElementTree as ET
from collections import Counter
import html

from tools import ensure_report_dir, get_priority_class, parse_rules, build_rules_rows


# 1. 调用 PMD 生成 XML 报告
def run_pmd(pmd_bin, source_dir, ruleset, report_path="report.xml"):
    if not os.path.exists(pmd_bin):
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
    cmd = [
        pmd_bin, "check",
        "-d", source_dir,
        "-R", ruleset,
        "-f", "xml",
        "-r", report_path
    ]
    print("Running:", " ".join(cmd))
    subprocess.run(cmd)
    print(f"PMD analysis completed, report saved at {report_path}")


# 2. 解析 XML 报告
def parse_report(xml_file):
    if not os.path.exists(xml_file):
        with open(xml_file, "w") as f:
            f.write("<pmd></pmd>")
    tree = ET.parse(xml_file)
    root = tree.getroot()

    # 打印调试信息（可选，调试用）
    print("[DEBUG] 根标签:", root.tag)  # 应该输出带命名空间的，如 {http://...}pmd

    # 提取命名空间
    # root.tag 是类似 '{http://pmd.sourceforge.net/report/2.0.0}pmd'
    if '}' in root.tag:
        namespace = root.tag.split('}')[0][1:]  # 取出 http://pmd.sourceforge.net/report/2.0.0
    else:
        namespace = ''  # 没有命名空间

    violations = []
    rule_counter = Counter()
    file_counter = Counter()

    # 构造带命名空间的 tag 查找方式
    ns = {'pmd': namespace} if namespace else {}

    # 方法1：推荐 —— 使用 findall 带命名空间参数
    for file_elem in root.findall(f'pmd:file', ns) if namespace else root.findall('file'):
        filename = file_elem.get('name')
        # 查找该文件下的所有 violation 节点
        for violation in file_elem.findall(f'pmd:violation', ns) if namespace else file_elem.findall('violation'):
            rule = violation.get('rule')
            priority = int(violation.get("priority"))
            beginline = int(violation.get('beginline'))
            message = violation.text.strip() if violation.text else ""
            violations.append({
                "priority": get_priority_class(priority),
                "file": filename,
                "rule": rule,
                "line": beginline,
                "msg": message
            })
            rule_counter[rule] += 1
            file_counter[filename] += 1

    # 调试输出
    print(f"[DEBUG] 解析完成，共发现 {len(violations)} 个违规")
    # print(f"[DEBUG] 发现的规则有: {rule_counter}")
    # print(f"[DEBUG] 涉及的文件有: {file_counter}")

    return violations, rule_counter, file_counter


# 3. 生成 HTML 报告
def generate_html(ruleset, code_branch, issues, rule_counter, file_counter,elapsed, output="report.html"):
    total_issues = len(issues)
    total_files = len(file_counter)
    top_rules = ",  ".join([
        f"{r} ({c / total_issues * 100:.1f}%)"
        for r, c in rule_counter.most_common(5)
    ])

    # 图表数据
    rule_labels = list(rule_counter.keys())
    rule_data = list(rule_counter.values())
    file_labels = list(file_counter.keys())
    file_data = list(file_counter.values())

    rule_labels_js = json.dumps(rule_labels)
    rule_data_js = json.dumps(rule_data)
    file_labels_js = json.dumps(file_labels)
    file_data_js = json.dumps(file_data)

    count_high, count_warning, count_medium, count_info, count_low = 0, 0, 0, 0, 0

    # ===== 构建表格行 =====
    details_rows = ""
    for idx, issue in enumerate(issues):
        priority = issue["priority"]
        filename = issue["file"]
        rule = issue["rule"]
        line = issue["line"]
        msg = issue["msg"]

        if priority == "priority-high":
            count_high += 1
        elif priority == "priority-warning":
            count_warning += 1
        elif priority == "priority-medium":
            count_medium += 1
        elif priority == "priority-info":
            count_info += 1
        else:
            count_low += 1

        try:
            with open(filename, "r", encoding="utf-8") as f:
                lines = f.readlines()
                # 控制显示行数
            code_snippet = "".join(lines[max(0, line - 3): line + 2])
            code_snippet = html.escape(code_snippet)
        except Exception:
            code_snippet = "报告模板不可用"

        snippet_id = f"code_{idx}"
        details_rows += f"""
            <tr>
                <td class='{priority}'>{str(priority).replace("priority-", "")}</td>
                <td>{html.escape(filename)}</td>
                <td>{html.escape(rule)}</td>
                <td style="text-align: center;">{line}</td>
                <td>{html.escape(msg)}</td>
                <td><span class="btn" onclick="toggle('{snippet_id}')">查看代码</span></td>
            </tr>
            <tr>
                <td colspan="5">
                    <div id="{snippet_id}" class="code-block">{code_snippet}</div>
                </td>
            </tr>
        """

    # 拼接带百分比的字符串
    high_str = f"{count_high} ({count_high / total_issues * 100:.2f}%)" if total_issues else "0 (0%)"
    warning_str = f"{count_warning} ({count_warning / total_issues * 100:.2f}%)" if total_issues else "0 (0%)"
    medium_str = f"{count_medium} ({count_medium / total_issues * 100:.2f}%)" if total_issues else "0 (0%)"
    low_str = f"{count_low} ({count_low / total_issues * 100:.2f}%)" if total_issues else "0 (0%)"
    info_str = f"{count_info} ({count_info / total_issues * 100:.2f}%)" if total_issues else "0 (0%)"

    rules = parse_rules(ruleset)
    rules_rows = build_rules_rows(rules)
    report_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

    # ===== 读取模板 =====
    template_path = "templates/index.html"
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()

    # ===== 渲染模板 =====
    html_content = template.format(
        total_issues=total_issues,
        total_files=total_files,
        top_rules=top_rules,
        rule_labels=rule_labels_js,
        rule_data=rule_data_js,
        file_labels=file_labels_js,
        file_data=file_data_js,
        details_rows=details_rows,
        rules_rows=rules_rows,
        code_branch=code_branch,
        count_high=high_str,
        count_warning=warning_str,
        count_medium=medium_str,
        count_low=low_str,
        count_info=info_str,
        report_time=report_time,
        elapsed=elapsed
    )

    # ===== 输出报告 =====
    with open(output, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"🎉 HTML 报告已生成：{output}")


if __name__ == "__main__":
    # 1. todo 生成 XML 报告
    report_dir = ensure_report_dir()
    # time_now = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    # name = os.path.join(report_dir, time_now, time_now)
    name = "report"
    code_branch = "load_test"
    # ruleset="rules/check_rules.xml"
    # todo 后续可选规则
    ruleset = "rules/quickstart_new.xml"
    # ruleset="rules/codestyle.xml"
    # ruleset="rules/quickstart.xml"

    start_time = time.time()
    run_pmd(
        # 工具
        pmd_bin="/Users/mac/code/check/pmd-bin-7.16.0/bin/pmd",
        # 仓库位置 todo 后续补上分支
        source_dir="/Users/mac/code/ffff-app-api",
        ruleset=ruleset,
        report_path=f"{name}.xml"
    )
    elapsed = time.time() - start_time
    elapsed_str = f"{elapsed:.2f}"  # 保留两位小数
    print(f"PMD 执行耗时: {elapsed:.2f} 秒")

    # 2. 解析 XML
    issues, rule_counter, file_counter = parse_report(f"{name}.xml")
    print(f"共解析出 {len(issues)} 个违规")

    # 3. 生成 HTML 报告
    generate_html(ruleset, code_branch, issues, rule_counter, file_counter,elapsed_str, f"{name}.html")
