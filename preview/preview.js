const canvas = document.querySelector('#face');
const context = canvas.getContext('2d');
const battery = document.querySelector('#battery');
const steps = document.querySelector('#steps');
const temperature = document.querySelector('#temperature');
const weather = document.querySelector('#weather');
const notifications = document.querySelector('#notifications');
const samples = document.querySelector('#samples');
const panels = document.querySelector('#panels');

const clock = {
  normal: { x: [48, 136, 256, 344], y: 153 },
  overview: metrics.overview.clock,
  aod: { x: [102, 164, 248, 310], y: 195 },
};

function loadImage(path, directory = '../assets/') {
  const image = new Image();
  image.src = directory + path;
  return image.decode().then(() => image);
}

function loadSequence(directory, length, digits, start = 0) {
  return Promise.all(Array.from({ length }, (_, index) => {
    const filename = String(index + start).padStart(digits, '0');
    return loadImage(`${directory}/${filename}.png`);
  }));
}

function drawProgress(fraction, overview) {
  if (fraction > 0) {
    const arc = overview ? metrics.overview.goalArc
      : { start: -90, sweep: 360, radius: metrics.goalRadius, width: metrics.goalWidth };
    const start = arc.start * Math.PI / 180;
    const end = (arc.start + arc.sweep * fraction) * Math.PI / 180;
    context.beginPath();
    context.arc(233, 233, arc.radius - arc.width / 2, start, end, arc.sweep < 0);
    context.strokeStyle = '#ff494f';
    context.lineWidth = arc.width;
    context.stroke();
  }
}

function drawMetrics(art, panel, fraction) {
  const [x, y] = metrics.position;
  const fields = metrics.panels[panel];
  context.drawImage(art.panelImages[panel], x, y);
  context.font = '20px Menlo, monospace';
  context.textBaseline = 'middle';
  context.textAlign = 'left';
  context.fillStyle = '#f3f0ea';
  for (const field of fields) {
    context.fillText(field.value, x + field.x, y + field.y + 2);
  }

  if (panel === 'activity' && fraction > 0) {
    const [barX, barY, width, height] = metrics.goalBar;
    context.fillStyle = '#ff494f';
    context.fillRect(x + barX, y + barY, width * fraction, height);
  }

  return fields.map(({ label, value }) => `${label} ${value}.`).join(' ');
}

function drawCalendar(art, now, x, y) {
  const day = String(now.getDate()).padStart(2, '0');
  const weekday = (now.getDay() + 6) % 7;
  [art.weekdays[weekday], art.months[now.getMonth()], art.days[Number(day[0])], art.days[Number(day[1])]]
    .forEach((image, index) => context.drawImage(image, x[index], y));
}

function drawBatteryRim(layout, charge) {
  const litDots = Math.round(layout.dots.length * Number(charge) / 100);
  context.fillStyle = layout.color;
  for (const [x, y, radius] of layout.dots.slice(0, litDots)) {
    context.beginPath();
    context.arc(x, y, radius, 0, Math.PI * 2);
    context.fill();
  }
}

function drawOverview(art, reading, now, second) {
  const layout = metrics.overview;
  drawBatteryRim(layout.battery, reading.charge);
  if (reading.notifications) {
    context.drawImage(art.notification, ...layout.notification);
  }
  Array.from(second).forEach((digit, index) => {
    context.drawImage(art.seconds[Number(digit)], layout.secondsX[index], layout.secondsY);
  });
  const [dayHigh, dayLow] = String(now.getDate()).padStart(2, '0');
  [art.overviewDays[Number(dayHigh)], art.overviewDays[Number(dayLow)], art.numericMonths[now.getMonth()]]
    .forEach((image, index) => context.drawImage(image, layout.dateX[index], layout.dateY));
  context.drawImage(art.weatherIcons[reading.weatherId], ...layout.weather);
  context.fillStyle = '#f3f0ea';
  context.textBaseline = 'middle';
  context.font = `${layout.dateWeatherSize}px Menlo, monospace`;
  context.textAlign = 'left';
  context.fillText(reading.degrees, ...layout.temperature);
  context.font = '17px Menlo, monospace';
  for (const event of layout.solar) {
    context.fillText(event.value, event.x, event.y + 2);
  }
  context.textAlign = 'center';
  for (const field of layout.fields) {
    context.font = `${field.size}px Menlo, monospace`;
    const value = field.label === 'Steps' ? reading.stepCount : field.value;
    context.fillText(value, field.x, field.y + 2);
  }

  return [...layout.solar, ...layout.fields.filter(({ label }) => label !== 'Steps')]
    .map(({ label, value }) => `${label} ${value}.`).join(' ');
}

function drawFace(art, reading, now = new Date()) {
  const { background, digits, weatherIcons } = art;
  const { mode, panel, charge, stepCount, degrees, condition, weatherId } = reading;
  const overview = mode === 'normal' && panel === 'overview';
  const face = overview ? 'overview' : mode;
  const hour = String(now.getHours()).padStart(2, '0');
  const minute = String(now.getMinutes()).padStart(2, '0');
  const second = String(now.getSeconds()).padStart(2, '0');

  context.drawImage(background[face], 0, 0);
  Array.from(hour + minute).forEach((digit, index) => {
    context.drawImage(digits[face][Number(digit)], clock[face].x[index], clock[face].y);
  });

  const time = overview ? `${hour}:${minute}:${second}` : `${hour}:${minute}`;
  let description = `${time}. Always-on display.`;
  if (mode === 'normal') {
    const ratio = stepCount / metrics.goal;
    const fraction = Math.min(ratio, 1);
    drawProgress(fraction, overview);
    let metricText;
    if (overview) {
      metricText = drawOverview(art, reading, now, second);
    } else {
      drawCalendar(art, now, [102, 155, 205, 219], 98);
      context.drawImage(weatherIcons[weatherId], 273, 98);
      context.font = '16px Menlo, monospace';
      context.textBaseline = 'middle';
      context.textAlign = 'left';
      context.fillStyle = '#f3f0ea';
      context.fillText(`${charge}%`, 165, 57);
      context.fillText(stepCount, 287, 57);
      context.font = '18px Menlo, monospace';
      context.textAlign = 'right';
      context.fillText(degrees, 364, 112);
      metricText = drawMetrics(art, panel, fraction);
    }
    const weatherText = degrees === '–' ? 'Weather unavailable.' : `${condition}, ${degrees}.`;
    const progress = Math.round(ratio * 100);
    const date = overview
      ? new Intl.DateTimeFormat('en-GB', { day: '2-digit', month: '2-digit' }).format(now)
      : new Intl.DateTimeFormat('en-US', { dateStyle: 'full' }).format(now);
    const notificationText = overview && reading.notifications ? ' Unread notifications.' : '';
    description = `${time}. ${date}. Sample data: ${weatherText}${notificationText} Battery ${charge}%. ${stepCount} steps, ${progress}% of goal. ${metricText}`;
  }

  canvas.setAttribute('aria-label', description);
}

async function start() {
  const [normal, overview, aod, normalDigits, overviewDigits, aodDigits, seconds, weekdays, days, overviewDays, months, numericMonths, notification, weatherEntries, panelEntries] = await Promise.all([
    loadImage('normal/background.png'), loadImage('overview/background.png'), loadImage('aod/background.png'),
    loadSequence('normal/time', 10, 1), loadSequence('overview/time', 10, 1), loadSequence('aod/time', 10, 1),
    loadSequence('overview/seconds', 10, 1),
    loadSequence('normal/weekday', 7, 2), loadSequence('normal/day', 10, 2), loadSequence('overview/day', 10, 2),
    loadSequence('normal/month', 12, 2),
    loadSequence('overview/month', 12, 2, 1),
    loadImage('notification.png', ''),
    Promise.all(Array.from(weather.options, async ({ value }) => [value, await loadImage(`normal/weather/${value}.png`)])),
    Promise.all(Object.keys(metrics.panels).map(async name => [name, await loadImage(`normal/panels/${name}/labels.png`)])),
  ]);
  const art = { background: { normal, overview, aod }, digits: { normal: normalDigits, overview: overviewDigits, aod: aodDigits }, seconds,
    weekdays, days, overviewDays, months, numericMonths, notification, weatherIcons: Object.fromEntries(weatherEntries),
    panelImages: Object.fromEntries(panelEntries) };

  function render() {
    const mode = document.querySelector('input[name="mode"]:checked').value;
    const panel = document.querySelector('input[name="panel"]:checked').value;
    const charge = battery.value;
    const stepCount = steps.value;
    const weatherId = weather.value;
    const condition = weather.selectedOptions[0].text;
    const unavailable = weatherId === '00-unknown';
    const degrees = unavailable ? '–' : `${temperature.value}°C`;
    samples.disabled = mode === 'aod';
    panels.disabled = mode === 'aod';
    temperature.disabled = unavailable;
    notifications.closest('label').hidden = mode !== 'normal' || panel !== 'overview';
    document.querySelector('#battery-value').value = `${charge}%`;
    document.querySelector('#steps-value').value = `${stepCount} / ${metrics.goal}`;
    document.querySelector('#temperature-value').value = degrees;
    drawFace(art, { mode, panel, charge, stepCount, degrees, condition, weatherId, notifications: notifications.checked });
  }

  document.querySelector('.controls').addEventListener('input', render);
  render();
  setInterval(render, 1000);
}

start().catch(() => {
  document.querySelector('#status').textContent = 'Static preview. Keep this file in the preview folder next to the project’s assets folder.';
});
