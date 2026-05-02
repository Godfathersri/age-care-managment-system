document.addEventListener("DOMContentLoaded", function () {
  const roleSelect = document.getElementById("role");
  const idFielddiv = document.getElementById("idnumber-div");

  toggleIdField(roleSelect.value);

  roleSelect.addEventListener("change", function () {
    toggleIdField(this.value);
  });

  function toggleIdField(role) {
    if (role === "Admin" || role === "Staff") {
      idFielddiv.style.display = "block";
    } else {
      idFielddiv.style.display = "none";
      document.getElementById("idnumber").value = "";
    }
  }
});

fetch('/api/client/prescriptions/')
  .then(response => response.json())
  .then(data => {
    const list = document.getElementById('prescription-list');
    if (data.length === 0) {
      list.innerHTML = '<li>No prescriptions found.</li>';
    } else {
      data.forEach(p => {
        const item = document.createElement('li');
        item.textContent = `${p.date_issued}: ${p.medicine_name} (${p.dosage}) - ${p.instructions}`;
        list.appendChild(item);
      });
    }
  });

  

