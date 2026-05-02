document.addEventListener("DOMContentLoaded", function () {
    const daysGrid = document.getElementById("calendar-dates-grid"); // updated ID
    const today = new Date();
    const year = today.getFullYear();
    const month = today.getMonth();
    const date = today.getDate();
  
    // Get first day of the month and total days
    const firstDay = new Date(year, month, 1).getDay();
    const daysInMonth = new Date(year, month + 1, 0).getDate();
  
    // Add blank slots for alignment
    for (let i = 0; i < firstDay; i++) {
      const blank = document.createElement("div");
      blank.classList.add("blank-day"); // optional class if you want to style blanks
      daysGrid.appendChild(blank);
    }
  
    // Fill in the actual days
    for (let i = 1; i <= daysInMonth; i++) {
      const day = document.createElement("div");
      day.textContent = i;
      if (i === date) {
        day.classList.add("today");
      }
      daysGrid.appendChild(day);
    }
  });
  