Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.color       = '#8a94a6';

const COLORS = {
  primary:  'rgba(108, 99, 255, 0.85)',
  success:  'rgba(78, 205, 196, 0.85)',
  warning:  'rgba(255, 217, 61, 0.85)',
  danger:   'rgba(255, 107, 107, 0.85)',
  info:     'rgba(77, 171, 247, 0.85)',
  purple:   'rgba(161, 140, 209, 0.85)',
};

const GRADE_COLORS = {
  'A+': '#065f46', 'A': '#059669', 'A-': '#34d399',
  'B+': '#1e40af', 'B': '#3b82f6', 'B-': '#93c5fd',
  'C+': '#92400e', 'C': '#d97706', 'C-': '#fcd34d',
  'D':  '#dc2626', 'F': '#991b1b',
};

function makeGradient(ctx, color1, color2) {
  const gradient = ctx.createLinearGradient(0, 0, 0, 300);
  gradient.addColorStop(0, color1);
  gradient.addColorStop(1, color2);
  return gradient;
}

async function fetchJSON(url) {
  const res = await fetch(url);
  return res.json();
}

// Dashboard charts
if (typeof API !== 'undefined') {
  // Grade Distribution (Doughnut)
  const gradeCtx = document.getElementById('gradeDistChart');
  if (gradeCtx) {
    fetchJSON(API.gradeDistUrl).then(data => {
      const filtered = data.labels
        .map((l, i) => ({ label: l, val: data.data[i] }))
        .filter(x => x.val > 0);

      new Chart(gradeCtx, {
        type: 'doughnut',
        data: {
          labels: filtered.map(x => x.label),
          datasets: [{
            data: filtered.map(x => x.val),
            backgroundColor: filtered.map(x => GRADE_COLORS[x.label] || '#888'),
            borderWidth: 2,
            borderColor: '#fff',
          }]
        },
        options: {
          responsive: true,
          plugins: {
            legend: { position: 'right', labels: { boxWidth: 14, font: { size: 12 } } }
          },
          cutout: '65%',
        }
      });
    });
  }

  // Subject Average (Bar)
  const subjectCtx = document.getElementById('subjectAvgChart');
  if (subjectCtx) {
    fetchJSON(API.subjectAvgUrl).then(data => {
      const grad = makeGradient(subjectCtx.getContext('2d'), 'rgba(108,99,255,0.9)', 'rgba(78,205,196,0.6)');
      new Chart(subjectCtx, {
        type: 'bar',
        data: {
          labels: data.labels,
          datasets: [{
            label: 'Average %',
            data: data.data,
            backgroundColor: grad,
            borderRadius: 10,
            borderSkipped: false,
          }]
        },
        options: {
          responsive: true,
          plugins: { legend: { display: false } },
          scales: {
            y: { beginAtZero: true, max: 100, grid: { color: 'rgba(0,0,0,0.05)' }, ticks: { callback: v => v + '%' } },
            x: { grid: { display: false } }
          }
        }
      });
    });
  }

  // Top Students (Horizontal Bar)
  const topCtx = document.getElementById('topStudentsChart');
  if (topCtx) {
    fetchJSON(API.topStudentsUrl).then(data => {
      new Chart(topCtx, {
        type: 'bar',
        data: {
          labels: data.labels,
          datasets: [{
            label: 'Average %',
            data: data.data,
            backgroundColor: data.data.map((v, i) => {
              const colors = ['#ffd700','#c0c0c0','#cd7f32','#6c63ff','#4ecdc4','#ff6b6b','#4dabf7','#a18cd1','#ffd93d','#44cf6c'];
              return colors[i] || COLORS.primary;
            }),
            borderRadius: 8,
          }]
        },
        options: {
          indexAxis: 'y',
          responsive: true,
          plugins: { legend: { display: false } },
          scales: {
            x: { beginAtZero: true, max: 100, grid: { color: 'rgba(0,0,0,0.05)' }, ticks: { callback: v => v + '%' } },
            y: { grid: { display: false } }
          }
        }
      });
    });
  }

  // Exam Trend (Line)
  const trendCtx = document.getElementById('examTrendChart');
  if (trendCtx) {
    fetchJSON(API.examTrendUrl).then(data => {
      new Chart(trendCtx, {
        type: 'line',
        data: {
          labels: data.labels,
          datasets: [{
            label: 'Average %',
            data: data.data,
            borderColor: '#6c63ff',
            backgroundColor: 'rgba(108,99,255,0.1)',
            borderWidth: 3,
            fill: true,
            tension: 0.4,
            pointBackgroundColor: '#6c63ff',
            pointRadius: 6,
            pointHoverRadius: 8,
          }]
        },
        options: {
          responsive: true,
          plugins: { legend: { display: false } },
          scales: {
            y: { beginAtZero: true, max: 100, grid: { color: 'rgba(0,0,0,0.05)' }, ticks: { callback: v => v + '%' } },
            x: { grid: { display: false } }
          }
        }
      });
    });
  }

  // Pass/Fail (Doughnut)
  const pfCtx = document.getElementById('passFailChart');
  if (pfCtx) {
    new Chart(pfCtx, {
      type: 'doughnut',
      data: {
        labels: ['Pass', 'Fail'],
        datasets: [{
          data: [API.passCount, API.failCount],
          backgroundColor: ['rgba(78,205,196,0.85)', 'rgba(255,107,107,0.85)'],
          borderWidth: 2, borderColor: '#fff',
        }]
      },
      options: {
        responsive: false,
        plugins: { legend: { display: false } },
        cutout: '70%',
      }
    });
  }

  // Class Performance (Bar) — used in analysis page
  const classCtx = document.getElementById('classChart');
  if (classCtx && API.classPerformanceUrl) {
    fetchJSON(API.classPerformanceUrl).then(data => {
      new Chart(classCtx, {
        type: 'bar',
        data: {
          labels: data.labels,
          datasets: [{
            label: 'Class Average %',
            data: data.data,
            backgroundColor: COLORS.purple,
            borderRadius: 10,
          }]
        },
        options: {
          responsive: true,
          plugins: { legend: { display: false } },
          scales: {
            y: { beginAtZero: true, max: 100, ticks: { callback: v => v + '%' }, grid: { color: 'rgba(0,0,0,0.05)' } },
            x: { grid: { display: false } }
          }
        }
      });
    });
  }
}
