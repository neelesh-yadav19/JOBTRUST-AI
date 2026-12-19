fetch('/admin/api/stats').then(r => r.json()).then(s => {
  const st = s.app_status, rk = s.risk_levels;
  new Chart(document.getElementById('c1'), {type: 'bar',
    data: {labels: Object.keys(st), datasets: [{label: 'Applications', data: Object.values(st), backgroundColor: '#4f46e5'}]},
    options: {plugins: {legend: {display: false}}, scales: {y: {beginAtZero: true, ticks: {precision: 0}}}}});
  new Chart(document.getElementById('c2'), {type: 'doughnut',
    data: {labels: Object.keys(rk), datasets: [{data: Object.values(rk), backgroundColor: ['#198754', '#ffc107', '#dc3545']}]}});
});
