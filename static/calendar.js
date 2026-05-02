const daysContainer = document.querySelector('.calendar-days');
const monthDisplay = document.querySelector('.month');

function generateCalendarDays() {
  const today = new Date();
  const dayContainer = daysContainer;
  dayContainer.innerHTML = '';

  // Show today and next 3 days
  for (let i = -1; i < 3; i++) {
    const dayDate = new Date(today);
    dayDate.setDate(today.getDate() + i);

    const div = document.createElement('div');
    div.className = 'day';

    if (dayDate.toDateString() === today.toDateString()) {
      div.classList.add('active');
    }

    const dayLabel = dayDate.toLocaleDateString('en-US', { weekday: 'short' });
    div.innerHTML = `${dayLabel}<br>${dayDate.getDate()}`;
    dayContainer.appendChild(div);
  }

  const currentMonth = today.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
  monthDisplay.textContent = currentMonth;
}

window.addEventListener('DOMContentLoaded', generateCalendarDays);
