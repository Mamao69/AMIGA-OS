document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".edit-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            document.getElementById("edit-id").value = btn.dataset.id;
            document.getElementById("edit-name").value = btn.dataset.name;
            document.getElementById("edit-qty").value = btn.dataset.qty;
            document.getElementById("edit-min").value = btn.dataset.min;

            document.getElementById("editModal").style.display = "flex";
        });
    });
});

function openAddModal() {
    document.getElementById("addModal").style.display = "flex";
}

function closeModals() {
    document.querySelectorAll(".modal").forEach(m => m.style.display = "none");
}
