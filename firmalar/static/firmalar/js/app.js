document.addEventListener("DOMContentLoaded", function () {
    const modal = document.getElementById("firmaModal");
    const modalTitle = document.getElementById("firmaModalTitle");
    const firmaForm = document.getElementById("firmaForm");
    const filterForm = document.getElementById("firmaFilterForm");
    const searchInput = document.getElementById("firmaSearchInput");
    const sortSelect = document.getElementById("firmaSortSelect");

    function filterTableRowsInstant() {
        if (!searchInput) return;
        const query = searchInput.value.trim().toLocaleLowerCase("tr");
        const tableRows = document.querySelectorAll("tbody tr.firma-row");
        tableRows.forEach((row) => {
            const metin = row.textContent.toLocaleLowerCase("tr");
            row.style.display = !query || metin.includes(query) ? "" : "none";
        });
    }

    if (searchInput) {
        searchInput.addEventListener("input", filterTableRowsInstant);
    }

    if (sortSelect && filterForm) {
        sortSelect.addEventListener("change", function () {
            filterForm.submit();
        });
    }

    const openBtns = [
        document.getElementById("openFirmaModalBtn"),
        document.getElementById("openFirmaModalBtnInline"),
    ].filter(Boolean);
    const closeBtn = document.getElementById("closeFirmaModalBtn");
    const cancelBtn = document.getElementById("cancelFirmaModalBtn");

    function clearPdfSlots() {
        document.querySelectorAll(".current-pdf-slot").forEach((slot) => {
            slot.innerHTML = "";
        });
    }

    function showModal() {
        if (!modal) return;
        modal.classList.add("open");
        modal.style.display = "flex";
        modal.setAttribute("aria-hidden", "false");
    }

    function hideModal() {
        if (!modal) return;
        modal.classList.remove("open");
        modal.style.display = "none";
        modal.setAttribute("aria-hidden", "true");
    }

    function openCreateModal() {
        if (!modal || !firmaForm) return;
        firmaForm.reset();
        firmaForm.action = firmaForm.dataset.defaultAction || "/firmalar/ekle/";
        if (modalTitle) modalTitle.textContent = "Yeni Firma Ekle";
        clearPdfSlots();
        showModal();
    }

    async function openEditModal(detailUrl) {
        if (!modal || !firmaForm || !detailUrl) return;
        try {
            const resp = await fetch(detailUrl, {
                headers: { "X-Requested-With": "XMLHttpRequest" },
            });
            if (!resp.ok) {
                throw new Error(`Sunucu yanıtı hatalı (${resp.status}).`);
            }
            const data = await resp.json();

            firmaForm.reset();
            firmaForm.action = data.action_url;
            if (modalTitle) {
                modalTitle.textContent = `${data.fields.firma_adi || "Firma"} — Bilgiler ve PDF Yükleme`;
            }

            Object.entries(data.fields || {}).forEach(([name, value]) => {
                const input = firmaForm.querySelector(`[name="${name}"]`);
                if (input) {
                    input.value = value ?? "";
                }
            });

            clearPdfSlots();
            Object.entries(data.pdfs || {}).forEach(([fieldName, info]) => {
                const slot = firmaForm.querySelector(`.current-pdf-slot[data-pdf-slot="${fieldName}"]`);
                if (slot && info && info.url) {
                    slot.innerHTML = `Mevcut: <a href="${info.url}" target="_blank" rel="noopener noreferrer" class="pdf-link">${info.name || "PDF Aç"}</a>`;
                }
            });

            showModal();
        } catch (err) {
            console.error("Modal açma hatası:", err);
            alert(err.message || "Firma bilgileri yüklenirken hata oluştu.");
        }
    }

    openBtns.forEach((btn) => btn.addEventListener("click", openCreateModal));
    if (closeBtn) closeBtn.addEventListener("click", hideModal);
    if (cancelBtn) cancelBtn.addEventListener("click", hideModal);

    document.addEventListener("click", function (e) {
        const editBtn = e.target.closest(".open-edit-modal-btn");
        if (editBtn) {
            e.preventDefault();
            e.stopPropagation();
            const url = editBtn.getAttribute("data-detail-url");
            openEditModal(url);
            return;
        }

        if (e.target.closest("a, button, form, input, select, textarea, label")) {
            return;
        }

        const row = e.target.closest("tr.firma-row[data-detail-url]");
        if (row) {
            const url = row.getAttribute("data-detail-url");
            openEditModal(url);
        }
    });

    if (modal) {
        modal.addEventListener("click", function (e) {
            if (e.target === modal) {
                hideModal();
            }
        });
    }

    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") {
            hideModal();
        }
    });
});