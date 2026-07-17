document.addEventListener("DOMContentLoaded", () => {
    let products = [];
    let selectedProductId = null;

    const metricSkus = document.getElementById("metric-skus");
    const metricVal = document.getElementById("metric-val");
    const metricLow = document.getElementById("metric-low");
    const metricEmpty = document.getElementById("metric-empty");

    const productRows = document.getElementById("product-rows");
    const noSelectWarning = document.getElementById("no-select-warning");
    const stockForm = document.getElementById("stock-form");
    const selectedTitle = document.getElementById("selected-product-title");

    const stockAction = document.getElementById("stock-action");
    const stockQty = document.getElementById("stock-qty");
    const stockNotes = document.getElementById("stock-notes");

    const logsFeed = document.getElementById("logs-feed");

    const addBtn = document.getElementById("add-btn");
    const addModal = document.getElementById("add-modal");
    const closeModalBtn = document.getElementById("close-modal-btn");
    const addProductForm = document.getElementById("add-product-form");

    async function loadDashboard() {
        try {
            const statsRes = await fetch("/api/stats");
            const stats = await statsRes.json();
            
            const dbAlertBanner = document.getElementById("db-alert-banner");
            if (stats.db_status === "offline") {
                dbAlertBanner.classList.remove("hidden");
            } else {
                dbAlertBanner.classList.add("hidden");
            }

            updateStats(stats);

            const prodsRes = await fetch("/api/products");
            products = await prodsRes.json();
            renderProducts(products);

            const txnsRes = await fetch("/api/transactions");
            const txns = await txnsRes.json();
            renderTransactions(txns);
        } catch (error) {
            console.error("Error loading inventory dashboard:", error);
        }
    }

    function updateStats(stats) {
        metricSkus.textContent = stats.sku_count;
        metricVal.textContent = `$${stats.total_valuation.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        metricLow.textContent = stats.low_stock_count;
        metricEmpty.textContent = stats.out_of_stock_count;
    }

    function renderProducts(list) {
        productRows.innerHTML = "";
        list.forEach(p => {
            const tr = document.createElement("tr");
            if (selectedProductId === p.product_id) {
                tr.className = "selected";
            }

            let badgeClass = "badge-in";
            let statusText = "In Stock";
            if (p.quantity === 0) {
                badgeClass = "badge-out";
                statusText = "Out of Stock";
            } else if (p.quantity < p.min_stock) {
                badgeClass = "badge-low";
                statusText = "Low Stock";
            }

            tr.innerHTML = `
                <td><strong>${p.name}</strong></td>
                <td style="font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; color: #00F2FF;">${p.sku}</td>
                <td>${p.category}</td>
                <td>$${parseFloat(p.price).toFixed(2)}</td>
                <td style="font-weight: 700;">${p.quantity}</td>
                <td><span class="badge ${badgeClass}">${statusText}</span></td>
                <td>
                    <button class="delete-btn" data-id="${p.product_id}">Delete</button>
                </td>
            `;

            tr.addEventListener("click", (e) => {
                if (e.target.classList.contains("delete-btn")) return;
                
                document.querySelectorAll("#product-rows tr").forEach(row => row.classList.remove("selected"));
                tr.classList.add("selected");
                
                selectedProductId = p.product_id;
                selectedTitle.textContent = `${p.name} (${p.sku})`;
                noSelectWarning.classList.add("hidden");
                stockForm.classList.remove("hidden");
            });

            const delBtn = tr.querySelector(".delete-btn");
            delBtn.addEventListener("click", async (e) => {
                e.stopPropagation();
                const id = delBtn.getAttribute("data-id");
                if (confirm("Are you sure you want to delete this product?")) {
                    await deleteProduct(id);
                }
            });

            productRows.appendChild(tr);
        });
    }

    async function deleteProduct(id) {
        try {
            const res = await fetch(`/api/product/${id}`, { method: "DELETE" });
            if (res.ok) {
                if (selectedProductId === parseInt(id)) {
                    selectedProductId = null;
                    stockForm.classList.add("hidden");
                    noSelectWarning.classList.remove("hidden");
                }
                loadDashboard();
            }
        } catch (error) {
            console.error("Failed to delete product:", error);
        }
    }

    function renderTransactions(txns) {
        logsFeed.innerHTML = "";
        if (txns.length === 0) {
            logsFeed.innerHTML = "<p style='color: #64748B; text-align: center; margin-top: 20px; font-size: 0.8rem;'>No transactions recorded yet</p>";
            return;
        }

        txns.forEach(t => {
            const item = document.createElement("div");
            item.className = "log-item";
            
            const timeStr = t.date.substring(11, 16);
            const typeClass = t.type === "IN" ? "log-type-in" : "log-type-out";
            
            item.innerHTML = `
                <div class="log-left">
                    <span class="log-date">[${timeStr}]</span>
                    <span class="${typeClass}">${t.type}</span>
                    <span>${t.quantity} unit(s) of <strong>${t.product_name}</strong></span>
                </div>
                <div style="color: #94A3B8; max-width: 150px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
                    ${t.notes || ""}
                </div>
            `;
            logsFeed.appendChild(item);
        });
    }

    stockForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        if (!selectedProductId) return;

        const payload = {
            product_id: selectedProductId,
            type: stockAction.value,
            quantity: parseInt(stockQty.value),
            notes: stockNotes.value.trim()
        };

        try {
            const res = await fetch("/api/stock", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            if (!res.ok) {
                const err = await res.json();
                alert(err.error);
                return;
            }

            stockQty.value = "1";
            stockNotes.value = "";
            loadDashboard();
        } catch (error) {
            console.error("Stock adjustment failed:", error);
        }
    });

    addBtn.addEventListener("click", () => {
        addModal.classList.remove("hidden");
    });

    closeModalBtn.addEventListener("click", () => {
        addModal.classList.add("hidden");
        addProductForm.reset();
    });

    addProductForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const payload = {
            name: document.getElementById("add-name").value.trim(),
            sku: document.getElementById("add-sku").value.trim(),
            category: document.getElementById("add-category").value.trim(),
            quantity: parseInt(document.getElementById("add-quantity").value),
            price: floatVal(document.getElementById("add-price").value),
            min_stock: parseInt(document.getElementById("add-min-stock").value)
        };

        try {
            const res = await fetch("/api/products", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            if (!res.ok) {
                const err = await res.json();
                alert(err.error);
                return;
            }

            addModal.classList.add("hidden");
            addProductForm.reset();
            loadDashboard();
        } catch (error) {
            console.error("Failed to add product:", error);
        }
    });

    function floatVal(val) {
        const float = parseFloat(val);
        return isNaN(float) ? 0.0 : float;
    }

    loadDashboard();
});
