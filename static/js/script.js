// static/js/script.js

// =============================
// 1. toggle() 函数：用于“查看代码”按钮
// =============================
function toggle(id) {
    console.log("🔍 toggle() 被调用，尝试切换 id =", id); // ✅ 打印日志
    var el = document.getElementById(id);
    console.log("🔍 找到的元素 el =", el); // ✅ 是否为 null？
    if (el) {
        console.log("display before:", el.style.display);
        console.log("parent tr:", el.closest("tr"));
        console.log("🔍 元素存在，当前 display =", el.style.display);
        el.style.display = (el.style.display === "block") ? "none" : "block";
    } else {
        console.error("❌ 找不到 id 为 '" + id + "' 的元素！");
    }
}
document.addEventListener('DOMContentLoaded', function () {
    // 折叠面板逻辑
    document.querySelectorAll('.collapsible-header').forEach(header => {
        header.parentElement.classList.add('collapsed');
        header.onclick = function () {
            this.parentElement.classList.toggle('collapsed');
        };
    });

    // 事件委托：绑定在 table 或 table 外层 div 上
    const tableWrapper = document.getElementById("resizableTable").parentElement; // 或者用一个包裹 div
    tableWrapper.addEventListener("click", function(e) {
        const btn = e.target.closest(".view-code-btn");
        if (!btn) return; // 点击的不是按钮
        const id = btn.dataset.id;
        toggle(id);
    });
});
// =============================
// 3. 可折叠组件（.collapsible 标题点击展开/收起）
// =============================
document.addEventListener('DOMContentLoaded', function () {
    var headers = document.querySelectorAll('.collapsible-header');
    headers.forEach(function (header) {
        header.parentElement.classList.add('collapsed');
        header.onclick = function () {
            this.parentElement.classList.toggle('collapsed');
        };
    });
});

// =============================
// 2. 表格列宽拖拽功能（resizer）
// =============================
document.addEventListener("DOMContentLoaded", function () {
    const table = document.getElementById("resizableTable");
    if (!table) return; // 如果表格不存在，直接返回

    let currentTh, startX, startWidth;

    table.querySelectorAll(".resizer").forEach((resizer) => {
        resizer.addEventListener("mousedown", function (e) {
            currentTh = e.target.parentElement;
            startX = e.pageX;
            startWidth = currentTh.offsetWidth;
            document.addEventListener("mousemove", onMouseMove);
            document.addEventListener("mouseup", onMouseUp);
            e.preventDefault();
        });
    });

    function onMouseMove(e) {
        if (!currentTh) return;
        const dx = e.pageX - startX;
        currentTh.style.width = startWidth + dx + "px";
    }

    function onMouseUp() {
        document.removeEventListener("mousemove", onMouseMove);
        document.removeEventListener("mouseup", onMouseUp);
        currentTh = null;
    }
});


// =============================
// 4. 图表初始化逻辑（饼图 + 柱状图）
// =============================

// 这些变量将由 HTML 中的 <script> 标签提前定义好（见下方说明）
// 例如：
// const ruleLabels = ["规则1", "规则2"];
// const ruleData = [5, 3];
// const fileLabels = ["file1.py", "file2.py"];
// const fileData = [10, 7];

document.addEventListener('DOMContentLoaded', function () {
    // --- 饼图 ---
    const ctx1 = document.getElementById('pieChart');
    if (ctx1 && typeof ruleLabels !== 'undefined' && typeof ruleData !== 'undefined') {
        new Chart(ctx1, {
            type: 'pie',
            data: {
                labels: ruleLabels,
                datasets: [{
                    data: ruleData,
                    backgroundColor: [
                        '#ff6384', '#36a2eb', '#ffce56', '#4bc0c0',
                        '#9966ff', '#ff9f40', '#c9cbcf'
                    ]
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }

    // --- 柱状图 ---
    const ctx2 = document.getElementById('barChart');
    if (ctx2 && typeof fileLabels !== 'undefined' && typeof fileData !== 'undefined') {
        new Chart(ctx2, {
            type: 'bar',
            data: {
                labels: fileLabels,
                datasets: [{
                    label: '违规数量',
                    data: fileData,
                    backgroundColor: '#36a2eb'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });
    }
});

// =============================
// 5. 字段分类
// =============================
document.addEventListener('DOMContentLoaded', function () {
    const ruleFilter = document.getElementById('filter-rule');
    const priorityFilter = document.getElementById('filter-priority');
    const table = document.getElementById('resizableTable');
    const counter = document.getElementById('issue-count'); // 页面上显示计数的元素
    if (!table) return;

    const rows = table.querySelectorAll('tbody tr');
    const ruleValues = new Set();
    const priorityValues = new Set(["priority-high", "priority-warning", "priority-medium", "priority-low", "priority-info"]);

    rows.forEach(row => {
        const cells = row.querySelectorAll('td');
        if (cells.length >= 3) {
            const ruleCell = cells[2];
            const ruleText = ruleCell.textContent.trim();
            if (ruleText) ruleValues.add(ruleText);
        }
    });

    // 填充规则筛选下拉
    ruleValues.forEach(value => {
        const option = document.createElement('option');
        option.value = value;
        option.textContent = value;
        ruleFilter.appendChild(option);
    });

    // 监听筛选变化
    ruleFilter.addEventListener('change', filterTable);
    priorityFilter.addEventListener('change', filterTable);

    function filterTable() {
        const selectedRule = ruleFilter.value.trim().toLowerCase();
        const selectedPriority = priorityFilter.value.trim().toLowerCase();

        let visibleCount = 0; // 计数器

        for (let i = 0; i < rows.length; i += 2) {
            const issueRow = rows[i];
            const codeRow = rows[i + 1];

            const cells = issueRow.querySelectorAll('td');
            const ruleCell = cells[2]?.textContent?.trim().toLowerCase();
            const priorityCell = cells[0]?.textContent?.trim().toLowerCase();

            const matchRule = !selectedRule || (ruleCell && ruleCell.includes(selectedRule));
            const matchPriority = !selectedPriority || (priorityCell && priorityCell.includes(selectedPriority));

            if (matchRule && matchPriority) {
                issueRow.style.display = '';
                if (codeRow) codeRow.style.display = '';
                visibleCount += 1; // 计数增加
            } else {
                issueRow.style.display = 'none';
                if (codeRow) codeRow.style.display = 'none';
            }
        }

        // 更新计数显示
        if (counter) counter.textContent = `当前匹配违规条数：${visibleCount}`;
    }

    // 页面初始调用一次，显示总数
    filterTable();
});

// 规则筛选
document.getElementById("severityFilter").addEventListener("change", function () {
    const filter = this.value;
    const rows = document.querySelectorAll("#rulesTable tbody tr");

    let count = 1;
    rows.forEach(row => {
        const severity = row.cells[2].textContent.trim();
        if (filter === "all" || severity === filter) {
            row.style.display = "";
            row.cells[0].textContent = count++; // 更新序号
        } else {
            row.style.display = "none";
        }
    });
});

// 规则列宽拖拽
document.querySelectorAll("#rulesTable th").forEach(th => {
    const resizer = th.querySelector(".resizer");
    if (!resizer) return;

    let startX, startWidth;

    resizer.addEventListener("mousedown", function (e) {
        startX = e.pageX;
        startWidth = th.offsetWidth;

        function onMouseMove(e) {
            const newWidth = startWidth + (e.pageX - startX);
            th.style.width = newWidth + "px";
        }

        function onMouseUp() {
            document.removeEventListener("mousemove", onMouseMove);
            document.removeEventListener("mouseup", onMouseUp);
        }

        document.addEventListener("mousemove", onMouseMove);
        document.addEventListener("mouseup", onMouseUp);
    });
});