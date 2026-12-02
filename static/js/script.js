(function () {
    const root = document.documentElement;
    const savedTheme = localStorage.getItem("school-manager-theme");
    root.dataset.theme = savedTheme === "light" || savedTheme === "dark"
        ? savedTheme
        : (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    const body = document.body;
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const activeCharts = [];
    const themeButton = document.querySelector(".theme-toggle");
    const themeIcon = themeButton ? themeButton.querySelector(".theme-toggle-symbol") : null;
    const themeLabel = themeButton ? themeButton.querySelector(".theme-toggle-label") : null;

    function updateThemeButton() {
        const dark = root.dataset.theme === "dark";
        const metaTheme = document.querySelector('meta[name="theme-color"]');
        if (metaTheme) {
            metaTheme.content = dark ? "#111b25" : "#0f2a43";
        }
        if (themeButton) {
            themeButton.setAttribute("aria-label", dark ? "Activer le mode clair" : "Activer le mode sombre");
            themeButton.title = dark ? "Mode clair" : "Mode sombre";
        }
        if (themeIcon) {
            themeIcon.className = `bi ${dark ? "bi-sun" : "bi-moon-stars"} theme-toggle-symbol`;
        }
        if (themeLabel) {
            themeLabel.textContent = dark ? "Clair" : "Sombre";
        }
        activeCharts.forEach(function (chart) {
            const color = getComputedStyle(root).getPropertyValue("--muted").trim();
            const grid = getComputedStyle(root).getPropertyValue("--line").trim();
            chart.options.plugins.legend.labels.color = color;
            Object.values(chart.options.scales || {}).forEach(function (scale) {
                scale.ticks.color = color;
                scale.grid.color = grid;
            });
            chart.update("none");
        });
    }

    if (themeButton) {
        themeButton.addEventListener("click", function () {
            root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
            localStorage.setItem("school-manager-theme", root.dataset.theme);
            updateThemeButton();
        });
    }
    updateThemeButton();

    const sidebarToggle = document.querySelector("#sidebar-toggle");
    const sidebarBackdrop = document.querySelector("#sidebar-backdrop");
    const isMobile = window.matchMedia("(max-width: 900px)");

    function updateSidebarButton() {
        if (sidebarBackdrop) {
            sidebarBackdrop.hidden = !body.classList.contains("sidebar-open");
        }
        if (!sidebarToggle) {
            return;
        }
        if (isMobile.matches) {
            const open = body.classList.contains("sidebar-open");
            sidebarToggle.setAttribute("aria-expanded", String(open));
            sidebarToggle.setAttribute("aria-label", open ? "Fermer le menu" : "Ouvrir le menu");
            sidebarToggle.title = open ? "Fermer le menu" : "Ouvrir le menu";
        } else {
            const expanded = !body.classList.contains("sidebar-collapsed");
            sidebarToggle.setAttribute("aria-expanded", String(expanded));
            sidebarToggle.setAttribute("aria-label", expanded ? "Réduire le menu" : "Développer le menu");
            sidebarToggle.title = expanded ? "Réduire le menu" : "Développer le menu";
        }
    }

    if (sidebarToggle) {
        if (!isMobile.matches && localStorage.getItem("school-manager-sidebar-collapsed") === "true") {
            body.classList.add("sidebar-collapsed");
        }
        sidebarToggle.addEventListener("click", function () {
            if (isMobile.matches) {
                body.classList.toggle("sidebar-open");
            } else {
                body.classList.toggle("sidebar-collapsed");
                localStorage.setItem(
                    "school-manager-sidebar-collapsed",
                    String(body.classList.contains("sidebar-collapsed")),
                );
            }
            updateSidebarButton();
        });
    }
    if (sidebarBackdrop) {
        sidebarBackdrop.addEventListener("click", function () {
            body.classList.remove("sidebar-open");
            updateSidebarButton();
        });
    }
    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            body.classList.remove("sidebar-open");
            document.querySelectorAll(".topbar-popover[open]").forEach(function (popover) {
                popover.removeAttribute("open");
            });
            updateSidebarButton();
        }
    });
    isMobile.addEventListener("change", function () {
        body.classList.remove("sidebar-open");
        updateSidebarButton();
    });
    updateSidebarButton();

    function enhanceTable(table) {
        const tableBody = table.tBodies[0];
        if (!tableBody) {
            return null;
        }
        const rows = Array.from(tableBody.querySelectorAll("[data-table-row]"));
        const container = table.closest("[data-table-container]") || table.parentElement;
        const pagination = container.querySelector("[data-table-pagination]");
        const emptyMessage = container.querySelector("[data-table-empty]");
        const statusFilter = container.querySelector("[data-table-status-filter]");
        const pageSize = Number(table.dataset.pageSize || 0);
        const state = { query: "", page: 1, column: -1, direction: 1 };

        function filteredRows() {
            return rows.filter(function (row) {
                const text = (row.dataset.searchText || row.textContent).toLocaleLowerCase("fr");
                const matchesQuery = !state.query || text.includes(state.query);
                const matchesStatus = !statusFilter
                    || !statusFilter.value
                    || row.dataset.status === statusFilter.value;
                return matchesQuery && matchesStatus;
            });
        }

        document.querySelectorAll(".alert-dismissible .btn-close").forEach(function (button) {
            button.addEventListener("click", function () {
                button.closest(".alert-dismissible").remove();
            });
        });

        document.querySelectorAll("[data-print-page]").forEach(function (button) {
            button.addEventListener("click", function () {
                window.print();
            });
        });

        function renderPagination(matchingRows) {
            if (!pagination || !pageSize) {
                return;
            }
            if (!matchingRows.length) {
                pagination.hidden = true;
                pagination.replaceChildren();
                return;
            }
            pagination.hidden = false;
            const pageCount = Math.max(1, Math.ceil(matchingRows.length / pageSize));
            state.page = Math.min(state.page, pageCount);
            const start = matchingRows.length ? (state.page - 1) * pageSize + 1 : 0;
            const end = Math.min(state.page * pageSize, matchingRows.length);
            pagination.replaceChildren();

            const label = document.createElement("span");
            label.textContent = `${start}–${end} sur ${matchingRows.length}`;
            const actions = document.createElement("div");
            actions.className = "table-pagination__actions";
            [
                ["Précédent", state.page <= 1, -1],
                ["Suivant", state.page >= pageCount, 1],
            ].forEach(function (item) {
                const button = document.createElement("button");
                button.type = "button";
                button.textContent = item[0];
                button.disabled = item[1];
                button.addEventListener("click", function () {
                    state.page += item[2];
                    render();
                });
                actions.append(button);
            });
            pagination.append(label, actions);
        }

        function render() {
            const matchingRows = filteredRows();
            const visibleRows = pageSize
                ? matchingRows.slice((state.page - 1) * pageSize, state.page * pageSize)
                : matchingRows;
            rows.forEach(function (row) {
                row.hidden = !visibleRows.includes(row);
            });
            if (emptyMessage) {
                emptyMessage.hidden = rows.length === 0 || matchingRows.length > 0;
            }
            renderPagination(matchingRows);
            return matchingRows.length;
        }

        table.querySelectorAll("[data-sort-column]").forEach(function (button) {
            button.addEventListener("click", function () {
                const column = Number(button.dataset.sortColumn);
                state.direction = state.column === column ? state.direction * -1 : 1;
                state.column = column;
                rows.sort(function (left, right) {
                    const leftCell = left.cells[column];
                    const rightCell = right.cells[column];
                    const leftValue = leftCell.dataset.sortValue || leftCell.textContent.trim();
                    const rightValue = rightCell.dataset.sortValue || rightCell.textContent.trim();
                    return leftValue.localeCompare(rightValue, "fr", { numeric: true, sensitivity: "base" }) * state.direction;
                }).forEach(function (row) {
                    tableBody.append(row);
                });
                table.querySelectorAll("th[aria-sort]").forEach(function (heading) {
                    heading.removeAttribute("aria-sort");
                });
                button.closest("th").setAttribute("aria-sort", state.direction === 1 ? "ascending" : "descending");
                state.page = 1;
                render();
            });
        });

        if (statusFilter) {
            statusFilter.addEventListener("change", function () {
                state.page = 1;
                render();
            });
        }

        return {
            filter: function (query) {
                state.query = query.toLocaleLowerCase("fr");
                state.page = 1;
                return render();
            },
            rowCount: rows.length,
        };
    }

    const tableControllers = Array.from(document.querySelectorAll("[data-enhanced-table]"))
        .map(enhanceTable)
        .filter(Boolean);
    const globalSearch = document.querySelector("#global-search-input");
    const searchResults = document.querySelector("#global-search-results");
    const navigationLinks = Array.from(document.querySelectorAll(".sidebar .nav-link"));

    function updateGlobalSearch() {
        if (!globalSearch || !searchResults) {
            return;
        }
        const query = globalSearch.value.trim().toLocaleLowerCase("fr");
        const matchingRows = tableControllers.map(function (controller) {
            return controller.filter(query);
        }).reduce(function (total, count) {
            return total + count;
        }, 0);
        searchResults.replaceChildren();
        if (!query) {
            searchResults.hidden = true;
            globalSearch.setAttribute("aria-expanded", "false");
            return;
        }

        const matchingLinks = navigationLinks.filter(function (link) {
            return link.textContent.toLocaleLowerCase("fr").includes(query);
        });
        matchingLinks.forEach(function (link) {
            const result = document.createElement("a");
            result.href = link.href;
            const icon = document.createElement("i");
            icon.className = "bi bi-arrow-up-right";
            icon.setAttribute("aria-hidden", "true");
            result.append(icon, document.createTextNode(link.textContent.trim()));
            searchResults.append(result);
        });
        if (tableControllers.length) {
            const tableResult = document.createElement("p");
            tableResult.setAttribute("role", "status");
            tableResult.textContent = `${matchingRows} ligne${matchingRows === 1 ? "" : "s"} correspondante${matchingRows === 1 ? "" : "s"} dans les tableaux de cette page.`;
            searchResults.append(tableResult);
        }
        if (!matchingLinks.length && !tableControllers.length) {
            const empty = document.createElement("p");
            empty.textContent = "Aucune page correspondante.";
            searchResults.append(empty);
        }
        searchResults.hidden = false;
        globalSearch.setAttribute("aria-expanded", "true");
    }

    if (globalSearch) {
        globalSearch.addEventListener("input", updateGlobalSearch);
        globalSearch.addEventListener("keydown", function (event) {
            if (event.key === "Escape") {
                globalSearch.value = "";
                updateGlobalSearch();
                globalSearch.blur();
            }
        });
        document.addEventListener("click", function (event) {
            if (!event.target.closest(".global-search") && searchResults) {
                searchResults.hidden = true;
                globalSearch.setAttribute("aria-expanded", "false");
            }
        });
    }

    document.querySelectorAll("[data-count]").forEach(function (element) {
        const target = Number(element.dataset.count);
        if (!Number.isFinite(target)) {
            return;
        }
        if (reducedMotion || target === 0) {
            element.textContent = new Intl.NumberFormat("fr-FR").format(target);
            return;
        }
        const duration = 550;
        const start = performance.now();
        function tick(now) {
            const progress = Math.min((now - start) / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            element.textContent = new Intl.NumberFormat("fr-FR").format(Math.round(target * eased));
            if (progress < 1) {
                requestAnimationFrame(tick);
            }
        }
        requestAnimationFrame(tick);
    });

    function showChartEmpty(canvas, message) {
        canvas.hidden = true;
        const empty = canvas.parentElement.querySelector("[data-chart-empty]");
        if (empty) {
            empty.hidden = false;
            if (message) {
                const detail = empty.querySelector("[data-chart-empty-message]");
                if (detail) {
                    detail.textContent = message;
                }
            }
        }
    }

    function chartOptions() {
        const color = getComputedStyle(root).getPropertyValue("--muted").trim();
        return {
            responsive: true,
            maintainAspectRatio: false,
            animation: reducedMotion ? false : { duration: 500 },
            plugins: {
                legend: { position: "bottom", labels: { color: color, usePointStyle: true, boxWidth: 7, padding: 18 } },
            },
        };
    }

    const studentCanvas = document.querySelector("#student-program-chart");
    if (studentCanvas) {
        const counts = new Map();
        document.querySelectorAll("[data-student-track]").forEach(function (row) {
            const track = row.dataset.studentTrack || "Non renseignée";
            counts.set(track, (counts.get(track) || 0) + 1);
        });
        if (!window.Chart || !counts.size) {
            showChartEmpty(studentCanvas, counts.size ? "Le graphique n’a pas pu être chargé." : "Aucune filière disponible pour les dernières inscriptions affichées.");
        } else {
            activeCharts.push(new window.Chart(studentCanvas, {
                type: "doughnut",
                data: {
                    labels: Array.from(counts.keys()),
                    datasets: [{
                        data: Array.from(counts.values()),
                        backgroundColor: ["#1fa37a", "#4c8dbb", "#9a79c8", "#e4a449", "#d66c79", "#50a8a2"],
                        borderWidth: 0,
                        hoverOffset: 5,
                    }],
                },
                options: chartOptions(),
            }));
        }
    }

    const paymentCanvas = document.querySelector("#payments-month-chart");
    if (paymentCanvas) {
        const monthTotals = new Map();
        document.querySelectorAll("[data-payment-month]").forEach(function (row) {
            if (row.dataset.paymentStatus !== "paye") {
                return;
            }
            const month = row.dataset.paymentMonth;
            const amount = Number(row.dataset.paymentAmount);
            if (month && Number.isFinite(amount)) {
                monthTotals.set(month, (monthTotals.get(month) || 0) + amount);
            }
        });
        const months = Array.from(monthTotals.keys()).sort();
        if (!window.Chart || !months.length) {
            showChartEmpty(paymentCanvas, months.length ? "Le graphique n’a pas pu être chargé." : "Aucun paiement confirmé n’est disponible pour construire cette évolution.");
        } else {
            activeCharts.push(new window.Chart(paymentCanvas, {
                type: "bar",
                data: {
                    labels: months.map(function (month) {
                        const parts = month.split("-");
                        return new Intl.DateTimeFormat("fr-FR", { month: "short", year: "2-digit" })
                            .format(new Date(Number(parts[0]), Number(parts[1]) - 1, 1));
                    }),
                    datasets: [{
                        label: "Montant encaissé (FCFA)",
                        data: months.map(function (month) { return monthTotals.get(month); }),
                        backgroundColor: "rgba(31, 163, 122, .78)",
                        borderRadius: 7,
                        maxBarThickness: 64,
                    }],
                },
                options: {
                    ...chartOptions(),
                    scales: {
                        x: { ticks: { color: getComputedStyle(root).getPropertyValue("--muted").trim() }, grid: { color: getComputedStyle(root).getPropertyValue("--line").trim() } },
                        y: { beginAtZero: true, ticks: { color: getComputedStyle(root).getPropertyValue("--muted").trim(), callback: function (value) { return new Intl.NumberFormat("fr-FR", { notation: "compact" }).format(value); } }, grid: { color: getComputedStyle(root).getPropertyValue("--line").trim() } },
                    },
                },
            }));
        }
    }
}());
