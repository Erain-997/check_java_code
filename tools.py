import os
import xml.etree.ElementTree as ET
import html


def ensure_report_dir():
    """
    检查当前路径下是否存在 report 文件夹，如果不存在则创建。
    返回 report 文件夹的绝对路径。
    """
    report_dir = os.path.join(os.getcwd(), "report")
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        print(f"✅ 已创建目录: {report_dir}")
    else:
        print(f"📂 已存在目录: {report_dir}")
    return report_dir


def get_priority_class(priority):
    """返回对应 priority 的 CSS class 名称"""
    return {
        1: "priority-high",
        2: "priority-warning",
        3: "priority-medium",
        4: "priority-low",
        5: "priority-info"
    }.get(priority, "priority-info")


def parse_rules(ruleset_file):
    tree = ET.parse(ruleset_file)
    root = tree.getroot()
    ns = {"pmd": "http://pmd.sourceforge.net/ruleset/2.0.0"}

    rules = []
    for rule in root.findall("pmd:rule", ns):
        ref = rule.attrib.get("ref", "未知规则")
        if ref == "未知规则":
            ref = rule.attrib.get("name", "未知规则")
        priority = rule.find("pmd:priority", ns)
        priority_val = priority.text if priority is not None else "N/A"

        # 兼容 <description> 或者注释描述
        message = rule.find("pmd:description", ns)
        if message is not None and message.text:
            desc = message.text
        else:
            desc = "无描述"

        rules.append({
            "rule": ref,
            "priority": priority_val,
            "desc": desc
        })
        rules.sort(key=lambda x: x['priority'], reverse=False)
    return rules


def build_rules_rows(rules):
    rows = ""
    for idx, r in enumerate(rules, 1):
        priority = get_priority_class(int(r['priority'])).replace("priority-", "")
        rows += f"""
            <tr>
                <td>{idx}</td>
                <td>{html.escape(r['rule'])}</td>
                <td class="{html.escape(get_priority_class(int(r['priority'])))}">{html.escape(priority)}</td>
                <td>{html.escape(r['desc'])}</td>
            </tr>
        """
    return rows
