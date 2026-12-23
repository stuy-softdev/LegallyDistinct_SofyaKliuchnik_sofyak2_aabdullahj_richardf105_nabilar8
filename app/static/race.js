
// every number comes from sim.py

let canvas = document.getElementById("track");
let ctx = canvas.getContext("2d");
let race = JSON.parse(canvas.dataset.race);   // turns the text from the page back into data
let you = race.cars[race.cars.length - 1];    // you are always the last car in the list
let raceOver = race.lap === race.total;

// what sim.py calls each team -> the picture
let pictureNames = {
  "Alpine": "alpine",
  "Aston Martin": "astonmarton",
  "Audi": "audi",
  "Cadillac": "cadillac",
  "Ferrari": "ferrari",
  "Haas F1 Team": "haas",
  "McLaren": "mclaren",
  "Mercedes": "mercedes",
  "Racing Bulls": "racingbull",
  "Red Bull Racing": "redbull",
  "Williams": "william"
};

let pictures = {};
for (let team in pictureNames) {
  pictures[team] = new Image();
  pictures[team].src = canvas.dataset.pictures + pictureNames[team] + ".avif";
}

// how many laps a car has done. 12.5 means halfway through lap 13
function lapsDone(car, clock) {
  for (let lap = 1; lap < car.times.length; lap++) {
    if (clock < car.times[lap]) {
      let lapStart = car.times[lap - 1];
      let lapEnd = car.times[lap];
      let partOfLap = (clock - lapStart) / (lapEnd - lapStart);
      return lap - 1 + partOfLap;
    }
  }
  return car.times.length - 1;
}

// false if the car already retired
function isRacing(car, laps) {
  return car.out === null || laps <= car.out;
}

// your place while the cars are moving: count the cars ahead of you
function getPlace(clock) {
  let place = 1;
  for (let car of race.cars) {
    let laps = lapsDone(car, clock);
    if (isRacing(car, laps) && laps > lapsDone(you, clock)) {
      place++;
    }
  }
  return place;
}

// your place at the end of a lap: count the cars that finished it before you
function getPlaceAtLap(lap) {
  let place = 1;
  for (let car of race.cars) {
    if (isRacing(car, lap) && car.times[lap] < you.times[lap]) {
      place++;
    }
  }
  return place;
}

// when the first car finished this lap
function leaderTime(lap) {
  let best = you.times[lap];
  for (let car of race.cars) {
    if (isRacing(car, lap) && car.times[lap] < best) {
      best = car.times[lap];
    }
  }
  return best;
}

// find the smallest and biggest x and y
let minX = race.track[0][0];
let maxX = race.track[0][0];
let minY = race.track[0][1];
let maxY = race.track[0][1];
for (let point of race.track) {
  minX = Math.min(minX, point[0]);
  maxX = Math.max(maxX, point[0]);
  minY = Math.min(minY, point[1]);
  maxY = Math.max(maxY, point[1]);
}
let trackWidth = maxX - minX;
let trackHeight = maxY - minY;

let turned = trackHeight > trackWidth;
if (turned) {
  trackWidth = maxY - minY;
  trackHeight = maxX - minX;
}

// how much to shrink the track, leaving 60 pixels empty on each side
let scale = Math.min((canvas.width - 120) / trackWidth, (canvas.height - 120) / trackHeight);

// the empty space left over, split in half, puts the track in the middle
let spaceX = (canvas.width - trackWidth * scale) / 2;
let spaceY = (canvas.height - trackHeight * scale) / 2;

// save where every point goes on the canvas
let track = [];
for (let point of race.track) {
  let x = point[0] - minX;
  let y = maxY - point[1];      // flipped, because y goes down on a canvas
  if (turned) {
    x = point[1] - minY;
    y = point[0] - minX;
  }
  track.push([spaceX + x * scale, spaceY + y * scale]);
}

function drawTrack() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.strokeStyle = "white";
  ctx.lineWidth = 6;
  ctx.beginPath();
  for (let point of track) {
    ctx.lineTo(point[0], point[1]);
  }
  ctx.closePath();
  ctx.stroke();
}

function drawCar(car, laps) {
  let trips = laps * race.screen_laps / race.total;
  let partOfTrip = trips % 1;       
  let spot = Math.floor(partOfTrip * track.length);
  let x = track[spot][0];
  let y = track[spot][1];

  let picture = pictures[car.team];
  let width = 80;
  if (car.you) {
    width = 130;
  }
  let height = width * picture.height / picture.width;

  if (car.you) {
    ctx.fillStyle = "#fde8e8";      // the same pink as the page
    ctx.font = "bold 24px Times New Roman";
    ctx.textAlign = "center";
    ctx.fillText("YOU", x, y - height / 2 - 8);
  }

  // the pictures face right, so flip the car if it's going left
  let nextSpot = (spot + 5) % track.length;
  ctx.save();
  ctx.translate(x, y);
  if (track[nextSpot][0] < x) {
    ctx.scale(-1, 1);
  }
  ctx.drawImage(picture, -width / 2, -height / 2, width, height);
  ctx.restore();
}

function drawRace(clock) {
  drawTrack();
  for (let car of race.cars) {
    let laps = lapsDone(car, clock);
    if (isRacing(car, laps)) {
      drawCar(car, laps);
    }
  }
}

function showStatus(lap, place) {
  let text = "On the grid";
  if (lap > 0) {
    text = "Lap " + lap + "/" + race.total + "  |  P" + place + "  |  " + you.tyres[lap] + " tyres";
  }
  document.getElementById("race-status").textContent = text;
}

document.getElementById("circuit").textContent = race.circuit;

// start at the last decision and stop at the next one
// if it's the end of the race, stop when you cross the finish line
let startClock = leaderTime(race.from_lap);
let endClock = leaderTime(race.lap);
if (raceOver) {
  endClock = you.times[race.total];
}

// the whole race takes race_seconds (90) to watch, so the clock has to run faster than real life
let speed = race.total * race.base_lap / race.race_seconds;
let startedAt;
let timer;

function startRace() {
  startedAt = Date.now();
  timer = setInterval(update, 30);      // run update every 30 milliseconds
}

function update() {
  let secondsWatched = (Date.now() - startedAt) / 1000;
  let clock = startClock + secondsWatched * speed;

  if (clock >= endClock) {
    clearInterval(timer);
    drawRace(endClock);
    stopRace();
  } else {
    drawRace(clock);
    let lap = Math.floor(lapsDone(you, clock)) + 1;
    showStatus(lap, getPlace(clock));
  }
}

// the cars stopped, so show the result or the next decision
function stopRace() {
  let place = getPlaceAtLap(race.lap);
  showStatus(race.lap, place);

  let box = document.getElementById("decision");
  if (raceOver) {
    box = document.getElementById("result");
    document.getElementById("place").textContent = "P" + place;
  }
  box.hidden = false;
  box.scrollIntoView({ block: "nearest" });
}


window.addEventListener("load", startRace);
