/**
 * What each object does once its case is open.
 * A toy receives { node, content, office } and returns { view, update(dt, time), leave() }.
 * `node(name)` finds a model by name; every toy puts its models back in `leave`.
 */
import { AdditiveBlending, BufferAttribute, BufferGeometry, Color, InstancedMesh, LineBasicMaterial, LineSegments, Matrix4, MeshStandardMaterial, SphereGeometry, Vector3 } from './vendor/three.js';
import { h } from './dom.js';
import { Chain } from './chain.js';

const ease = (from, to, rate, dt) => from + (to - from) * (1 - Math.exp(-rate * dt));
/** The material of a part made of a single surface. */
export const skin = (part) => { let found; part.traverse((child) => { if (child.isMesh) found = child.material; }); return found; };
const degrees = (value) => (value * Math.PI) / 180;

function verdict() {
  const box = h('div.verdict', { role: 'status' });
  box.say = (tone, title, text) => {
    box.className = `verdict ${tone}`;
    box.replaceChildren(h('b', {}, title), text);
  };
  return box;
}

function slider(label, { min, max, step, value, show, change }) {
  const output = h('output', {}, show(value));
  const input = h('input', { type: 'range', min, max, step, value, 'aria-label': label });
  input.addEventListener('input', () => { output.textContent = show(+input.value); change(+input.value); });
  return h('label', {}, output, label, input);
}

const toy = (title, text, ...children) => h('div.toy', {}, h('h3', {}, title), h('p', {}, text), ...children);
const key = (label, onclick, kind = 'button.key') => h(kind, { type: 'button', onclick }, label);

// ---------- Tuladhara: refuse a bad rate ----------

function tuladhara({ node }) {
  const beam = node('scales_beam');
  const pans = [node('scales_pan_0'), node('scales_pan_1')];
  const rest = pans.map((pan) => pan.position.clone());
  const result = verdict();
  let offer = 0.4, limit = 1.0, angle = 0;

  function judge() {
    const arrives = Math.round(1000 * (1 - offer / 100));
    if (offer > limit) result.say('bad', 'Refused', `This offer is ${(offer - limit).toFixed(1)} points past your limit. The contract returns SpreadExceeded and no money moves.`);
    else result.say('good', 'Accepted', `For every 1,000 baht at the market rate, the family receives ${arrives}.`);
  }
  judge();
  const percent = (value) => `${value.toFixed(1)}% below market`;

  return {
    view: toy('Set the limit', 'You decide the worst rate you will accept. Then someone makes an offer.',
      slider('Your limit', { min: 0, max: 3, step: 0.1, value: limit, show: percent, change: (v) => { limit = v; judge(); } }),
      slider('Their offer', { min: 0, max: 3, step: 0.1, value: offer, show: percent, change: (v) => { offer = v; judge(); } }), result),
    update(dt) {
      const goal = degrees(Math.max(-14, Math.min(14, (limit - offer) * 9)));
      angle = ease(angle, goal, 3.2, dt);
      pose(angle);
    },
    leave: () => pose(0),
  };

  function pose(tilt) {
    beam.rotation.z = -tilt;
    pans.forEach((pan, i) => {
      const reach = rest[i].x;
      pan.position.set(reach * Math.cos(tilt), rest[i].y - reach * Math.sin(tilt), rest[i].z);
    });
  }
}

// ---------- Fever Oracle: watch an outbreak spread ----------

function fever({ node }) {
  const globe = node('globe');
  const count = 90;
  const points = Array.from({ length: count }, () => {
    const point = new Vector3().randomDirection().multiplyScalar(0.50 * Math.random() ** 0.40);
    return point;
  });
  const near = points.map((a, i) => points.flatMap((b, j) => (i !== j && a.distanceTo(b) < 0.19 ? [j] : [])));
  const people = new InstancedMesh(new SphereGeometry(0.017, 12, 10), new MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: 1 }), count);
  people.material.onBeforeCompile = (shader) => {
    shader.fragmentShader = shader.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= vColor.rgb;');
  };
  const wires = new BufferGeometry();
  wires.setAttribute('position', new BufferAttribute(new Float32Array(near.flatMap((list, i) => list.flatMap((j) => [...points[i], ...points[j]]))), 3));
  const web = new LineSegments(wires, new LineBasicMaterial({ color: 0x5b2bb8, transparent: true, opacity: 0.5, blending: AdditiveBlending }));
  globe.add(people, web);

  const calm = new Color(1.0, 0.45, 2.6), ill = new Color(4.2, 0.12, 0.3);
  let since, day, clock, spread = 35, alarm;
  const result = verdict();
  const matrix = new Matrix4(), color = new Color();

  function reset() {
    since = new Array(count).fill(null);
    day = 0; clock = 0; alarm = null;
    result.say('', 'All quiet', 'No cases in the network.');
  }

  function start() {
    reset();
    const linked = near.flatMap((list, i) => (list.length >= 3 ? [i] : []));
    since[linked[Math.floor(Math.random() * linked.length)]] = 0;
  }

  function nextDay() {
    day += 1;
    const ill = since.flatMap((d, i) => (d === null ? [] : [i]));
    for (const i of ill) for (const j of near[i]) if (since[j] === null && Math.random() < spread / 100) since[j] = day;
    const total = since.filter((d) => d !== null).length;
    if (total >= 6 && alarm === null) alarm = day;
    if (alarm === null) result.say('wait', `Day ${day}`, `${total} of ${count} people are ill. Not enough yet to raise an alert.`);
    else result.say('bad', `Alert since day ${alarm}`, `Day ${day}: ${total} of ${count} people are ill.`);
    return total > ill.length;
  }

  let running = false;
  reset();
  return {
    view: toy('Start an outbreak', 'Each light is a person, and each line is a contact. A toy model: the real prototype combines alert signals and patient risk scores.',
      slider('How easily it spreads', { min: 5, max: 90, step: 5, value: spread, show: (v) => `${v}%`, change: (v) => { spread = v; } }),
      h('div.row', {}, key('Start an outbreak', () => { start(); running = true; }, 'button.key.main'), key('Clear', () => { reset(); running = false; })), result),
    update(dt, time) {
      if (running && (clock += dt) > 0.55) { clock = 0; running = nextDay(); }
      points.forEach((point, i) => {
        const sick = since[i] !== null;
        const size = sick ? 1.45 + 0.3 * Math.sin(time * 6 + i) : 1;
        people.setMatrixAt(i, matrix.makeScale(size, size, size).setPosition(point));
        people.setColorAt(i, color.copy(sick ? ill : calm));
      });
      people.instanceMatrix.needsUpdate = people.instanceColor.needsUpdate = true;
      people.rotation.y = web.rotation.y = time * 0.12;
    },
    leave() {
      globe.remove(people, web);
      for (const part of [people, web]) { part.geometry.dispose(); part.material.dispose(); }
    },
  };
}

// ---------- Credora: check the claim against the bank ----------

function credora({ node }) {
  const shackle = node('lock_shackle'), ring = node('lock_ring'), lock = node('lock');
  const home = { y: shackle.position.y, x: lock.position.x, color: skin(ring).emissive.clone() };
  const result = verdict();
  let lift = 0.16, shake = 0;
  const lines = [
    { text: 'Reference 4471, 90,000 rupees', tone: 'good', title: 'Proven', why: 'The reference is there and the amount matches. The claim locks shut.', lift: 0 },
    { text: 'Reference 4471, 60,000 rupees', tone: 'bad', title: 'Contradicted', why: 'The reference is real, but the bank shows a different amount from the one the buyer gave.', lift: 0.24 },
    { text: 'No payment with that reference', tone: 'wait', title: 'Still open', why: 'Nothing proves or disproves it yet. Credora checks again when a newer statement arrives.', lift: 0.16 },
  ];
  const colors = { good: new Color(0.12, 1, 0.5), bad: new Color(1, 0.05, 0.15), wait: new Color(1, 0.5, 0.08) };
  const choices = lines.map((line) => h('button.key.choice', { type: 'button', 'aria-pressed': 'false', onclick: (event) => {
    choices.forEach((choice) => choice.setAttribute('aria-pressed', choice === event.currentTarget));
    lift = line.lift;
    shake = line.tone === 'bad' ? 1 : 0;
    skin(ring).emissive.copy(colors[line.tone]);
    result.say(line.tone, line.title, line.why);
  } }, line.text));
  result.say('', 'Waiting', 'Pick what the bank statement shows.');

  return {
    view: toy('“Already paid. 90,000 rupees, reference 4471.”', 'That is what the buyer says. What does the bank statement show?', ...choices, result),
    update(dt, time) {
      shackle.position.y = ease(shackle.position.y, home.y + lift, 9, dt);
      shake = Math.max(0, shake - dt * 1.6);
      lock.position.x = home.x + Math.sin(time * 60) * 0.02 * shake;
    },
    leave() {
      shackle.position.y = home.y;
      lock.position.x = home.x;
      skin(ring).emissive.copy(home.color);
    },
  };
}

// ---------- DuePilot: reminders that know when to stop ----------

function duepilot({ node }) {
  const hands = [0, 1, 2].map((i) => node(`clock_hand_${i}`)), bills = node('bills'), clock = node('clock');
  const plan = [3, 7];
  let day = 0, paid = null, turn = 0, goal = 0, ring = 0, pile = 1;
  const list = h('ul.plain'), result = verdict();
  const next = key('Next day', () => {
    day += 1;
    goal += Math.PI * 2;
    if (paid === null && plan.includes(day)) ring = 1;
    draw();
  }, 'button.key.main');
  const pay = key('The buyer pays', () => { paid = day; draw(); });
  const reset = key('Start again', () => { day = 0; paid = null; draw(); });

  function draw() {
    list.replaceChildren(...plan.map((when, i) => {
      const sent = when <= day && (paid === null || when <= paid);
      const state = sent ? 'Sent' : paid !== null ? 'Cancelled' : `Planned for day ${when}`;
      return h('li', {}, h('b', {}, `Reminder ${i + 1}`), h('span', {}, state));
    }));
    pay.disabled = paid !== null;
    next.disabled = day >= 9;
    if (paid !== null) result.say('good', `Paid on day ${paid}`, 'Every reminder that had not gone out yet is cancelled.');
    else if (day >= plan[1]) result.say('bad', `Day ${day}`, 'Both reminders have gone out and the bill is still unpaid.');
    else result.say('wait', `Day ${day}`, 'The bill is unpaid. Reminders go out on schedule.');
  }
  draw();
  return {
    view: toy('Chase a late bill', 'Two reminders are approved. Move time forward, and have the buyer pay whenever you like.', list, h('div.row', {}, next, pay, reset), result),
    update(dt, time) {
      turn = ease(turn, goal, 3, dt);
      hands[1].rotation.z = -turn;
      hands[0].rotation.z = -turn / 12;
      hands[2].rotation.z = paid === null ? -time * 0.105 : hands[2].rotation.z;
      ring = Math.max(0, ring - dt);
      clock.position.y = clock.userData.y + Math.abs(Math.sin(time * 46)) * 0.03 * ring;
      pile = ease(pile, paid === null ? 1 : 0.35, 4, dt);
      bills.scale.y = pile;
    },
    leave() {
      hands.forEach((hand) => { hand.rotation.z = 0; });
      clock.position.y = clock.userData.y;
      bills.scale.y = 1;
    },
  };
}

// ---------- REV: keep the beat ----------

function rev({ node }) {
  const heart = node('heart');
  const flesh = skin(heart), light = flesh.emissiveIntensity;
  const beats = [];
  let pump = 0;
  const rate = h('div.big', {}, '0 ', h('small', {}, 'per minute'));
  const result = verdict();
  result.say('', 'Ready', 'Tap at least three times to see your rhythm.');

  function beat() {
    const now = performance.now();
    if (beats.length && now - beats.at(-1) > 2000) beats.length = 0;
    beats.push(now);
    if (beats.length > 6) beats.shift();
    pump = 1;
    if (beats.length < 3) return;
    const bpm = Math.round((60000 * (beats.length - 1)) / (beats.at(-1) - beats[0]));
    rate.firstChild.textContent = `${bpm} `;
    if (bpm < 100) result.say('wait', 'Too slow', 'Push faster. Aim for 100 to 120.');
    else if (bpm > 120) result.say('bad', 'Too fast', 'Ease off. Aim for 100 to 120.');
    else result.say('good', 'Good rhythm', 'Keep going, just like that.');
  }
  const onkey = (event) => { if (event.code === 'Space' && !event.repeat) { event.preventDefault(); beat(); } };
  addEventListener('keydown', onkey);

  return {
    view: toy('Keep the heart going', 'Tap the button or press the space bar. REV coaches the same 100 to 120 a minute, with no signal needed. This is a toy, not training.',
      h('button.beat', { type: 'button', onpointerdown: beat }, 'Push'), h('div.row', {}, rate), result),
    update(dt) {
      pump = Math.max(0, pump - dt * 4.5);
      const squeeze = Math.sin(pump * Math.PI) * 0.13;
      heart.scale.set(1 + squeeze, 1 - squeeze * 0.4, 1 + squeeze);
      flesh.emissiveIntensity = light + pump * 0.8;
    },
    leave() {
      removeEventListener('keydown', onkey);
      heart.scale.set(1, 1, 1);
      flesh.emissiveIntensity = light;
    },
  };
}

// ---------- AEGIS: stop the chain reaction ----------

function aegis({ node }) {
  const wall = 9;
  const tiles = Array.from({ length: 15 }, (_, i) => (i === wall ? null : node(`domino_${String(i).padStart(2, '0')}`)));
  const shield = node('shield');
  let armed = true, falling = false, speed;
  const result = verdict();
  const crash = key('Crash the market', () => { reset(); falling = true; crash.disabled = true; }, 'button.key.main');
  const arm = key('Breaker: on', () => { armed = !armed; arm.textContent = `Breaker: ${armed ? 'on' : 'off'}`; arm.setAttribute('aria-pressed', armed); reset(); });
  arm.setAttribute('aria-pressed', true);

  function reset() {
    falling = false;
    speed = new Array(15).fill(0);
    tiles.forEach((tile) => { if (tile) tile.rotation.z = 0; });
    crash.disabled = false;
    result.say('', 'Standing', armed ? 'Fourteen protocols lean on each other. The breaker is ready.' : 'The breaker is off. Nothing stands in the way.');
  }
  reset();

  /** Final angle: a tile lies on the next one, and the last before the shield leans on the glass. */
  const last = () => (armed ? wall - 1 : 14);
  const angle = (i) => degrees(armed && i === wall - 1 ? 27 : i === 14 ? 90 : armed ? 62 - 3.4 * i : 64);

  return {
    view: toy('Set off a crash', 'Each tile is a protocol that depends on the one before it.', h('div.row', {}, crash, arm, key('Stand them up', reset)), result),
    update(dt) {
      shield.position.y = ease(shield.position.y, armed ? 0 : -1.05, 6, dt);
      shield.visible = shield.position.y > -1;
      if (!falling) return;
      let moving = false;
      let before = null;
      tiles.forEach((tile, i) => {
        if (!tile || i > last()) return;
        const pushed = before === null || -before.rotation.z > degrees(i === wall + 1 ? 40 : 16);
        const goal = angle(i);
        if (pushed && -tile.rotation.z < goal) {
          speed[i] += dt * (9 + 26 * Math.sin(-tile.rotation.z));
          tile.rotation.z = -Math.min(goal, -tile.rotation.z + speed[i] * dt);
          moving = true;
        } else if (!pushed) moving = true;
        before = tile;
      });
      if (!moving) {
        falling = false;
        if (armed) result.say('good', 'Stopped', 'The breaker slowed the fall and the rest are still standing. In AEGIS, withdrawals stay open the whole time.');
        else result.say('bad', 'Everything fell', 'With no breaker, one failure took down the whole line.');
      }
    },
    leave() { reset(); shield.position.y = 0; shield.visible = true; },
  };
}

// ---------- the chain of evidence: change one block and watch it break ----------

function chain({ node, content }) {
  const models = content.blocks.map((_, i) => node(`block_${i}`));
  const joints = [null, node('link_1'), node('link_2'), node('link_3')];
  const height = models[0].position.y;
  const book = new Chain(content.blocks.map(({ name, field }) => `${name} runs on ${field}`));
  const cards = content.blocks.map((block, i) => card(block, i));
  let states = cards.map(() => ({ intact: true }));
  const summary = verdict();

  function card(block, i) {
    const input = h('input', { type: 'text', value: book.blocks[i].data, 'aria-label': `Contents of ${block.number}` });
    input.addEventListener('input', () => { book.blocks[i].data = input.value; refresh(); });
    const state = h('span.state'), code = h('code');
    const reseal = key('Seal this block again', async () => { book.blocks[i].prev = i ? book.blocks[i - 1].seal : book.blocks[i].prev; book.blocks[i].seal = await book.compute(i); refresh(); });
    const view = h('div.block', { style: `--tone:${block.color}` }, state, h('p.label', {}, `${block.number}  /  ${block.field}`), input, code, h('div.row', {}, reseal));
    return { view, state, code, reseal };
  }

  async function refresh() {
    states = await book.check();
    states.forEach(({ now, intact }, i) => {
      const { view, state, code, reseal } = cards[i];
      view.classList.toggle('broken', !intact);
      state.textContent = intact ? 'Intact' : 'Broken';
      code.replaceChildren(`fingerprint ${now.slice(0, 16)}`, h('br'), `block before  ${book.blocks[i].prev.slice(0, 16)}`);
      reseal.hidden = intact;
    });
    const first = states.findIndex(({ intact }) => !intact);
    if (first < 0) summary.say('good', 'Every block matches', 'Now change a word in any block.');
    else if (first === states.length - 1) summary.say('bad', 'The last block is broken', 'Its contents no longer match its fingerprint.');
    else summary.say('bad', `Broken from block ${first + 1} on`, 'Seal it again and the next block breaks instead. To hide one lie, you have to redo everything after it.');
  }
  book.sealFrom(0).then(refresh);

  const files = content.blocks.map((block) => h('li', {}, h('b', {}, `${block.name}: ${block.ask}`), h('span', {}, `${block.copy} ${block.note}. `),
    h('div.links', { style: 'margin-top:9px' }, ...block.links.map(({ title, url }) => h('a.key', { href: url, target: '_blank', rel: 'noopener' }, title)))));

  return {
    view: h('div', {}, toy('Tamper with the evidence', 'Each block carries the fingerprint of the one before it. These are real SHA-256 fingerprints, worked out in your browser.', summary, ...cards.map(({ view }) => view)),
      h('h3', {}, 'The four builds'), h('ul.plain', {}, ...files)),
    update(dt, time) {
      models.forEach((model, i) => {
        const broken = !states[i].intact;
        model.position.y = height + Math.sin(time * 1.3 + i) * 0.03;
        model.rotation.y = broken ? Math.sin(time * 34 + i) * 0.045 : ease(model.rotation.y, Math.sin(time * 0.5 + i) * 0.16, 4, dt);
        model.traverse((part) => { if (part.isMesh && part.material.userData.glow) part.material.emissiveIntensity = part.material.userData.glow * (broken ? 0.35 + 0.35 * Math.sin(time * 21 + i * 2) : 1); });
        if (joints[i]) joints[i].position.y = ease(joints[i].position.y, joints[i].userData.y - (broken ? 0.5 : 0), 5, dt);
      });
    },
    leave() {
      models.forEach((model) => {
        model.position.y = height;
        model.rotation.y = 0;
        model.traverse((part) => { if (part.isMesh && part.material.userData.glow) part.material.emissiveIntensity = part.material.userData.glow; });
      });
      joints.forEach((joint) => { if (joint) joint.position.y = joint.userData.y; });
    },
  };
}

// ---------- the detective: he answers without a word ----------

function detective({ node, content }) {
  const head = node('detective_head');
  const from = head.rotation.clone();
  let nod = 0, shake = 0;
  const cards = content.questions.map((item) => {
    const result = verdict();
    result.hidden = true;
    const answer = (word) => {
      const right = word === item.truth;
      nod = item.truth === 'Yes' ? 1 : 0;
      shake = item.truth === 'No' ? 1 : 0;
      result.hidden = false;
      result.say(right ? 'good' : 'bad', right ? 'Case solved' : 'Look again', `${item.truth === 'Yes' ? 'He nods.' : 'He shakes his head.'} ${item.why} `);
      result.append(h('a', { href: item.proof.url, target: '_blank', rel: 'noopener' }, item.proof.title));
    };
    return h('div.toy', {}, h('p.label', {}, item.project), h('p', { style: 'color:inherit;font-weight:600;font-size:15.5px;margin:4px 0 0' }, item.ask), h('div.row', {}, key('I say yes', () => answer('Yes')), key('I say no', () => answer('No'))), result);
  });
  return {
    view: h('div', {}, ...cards),
    update(dt, time) {
      nod = Math.max(0, nod - dt * 0.55);
      shake = Math.max(0, shake - dt * 0.55);
      head.rotation.x = from.x + Math.sin(nod * 18) * 0.16 * Math.min(1, nod * 2);
      head.rotation.y = from.y + Math.sin(shake * 20) * 0.30 * Math.min(1, shake * 2) + Math.sin(time * 0.6) * 0.04;
    },
    leave: () => head.rotation.copy(from),
  };
}

export const toys = { tuladhara, fever, credora, duepilot, rev, aegis, chain, detective };
