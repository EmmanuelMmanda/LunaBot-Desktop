const examples = {
  health: {
    title: 'XAUUSD · Demo health',
    request: 'Can I trade XAUUSD on my Demo account right now?',
    steps: [
      ['Confirm account', 'Sample Demo account · connected'],
      ['Count exposure', '2 open positions · 1 pending order'],
      ['Check XAUUSD', 'Last quote 94 s ago · stale'],
      ['Review restrictions', 'New entry needs a fresh quote'],
      ['Give next step', 'Refresh the feed and check again. No order sent.'],
    ],
    decision: 'WAIT FOR A FRESH QUOTE',
    reply: [
      'I found two positions and one pending order. XAUUSD has not updated for ',
      '94 seconds',
      ', so I would wait.',
    ],
    summary:
      'The account is connected, but the example XAUUSD quote is stale. New entry stays blocked until a fresh price and risk check are available.',
    next: 'Refresh the feed, then ask LunaBot to check again.',
  },
  strategy: {
    title: 'XAUUSD · strategy decision',
    request: 'Why did my XAUUSD strategy skip its last setup?',
    steps: [
      ['Find deployment', 'XAUUSD · M5 · observing'],
      ['Read saved rule', 'Maximum spread 25 pt'],
      ['Find decision', 'Signal at 14:35 UTC'],
      ['Explain rejection', 'Observed spread 38 pt · limit exceeded'],
      ['Give next step', 'Review conditions before changing the rule.'],
    ],
    decision: 'NO TRADE · SPREAD LIMIT',
    reply: [
      'The M5 candle rule passed. Spread was ',
      '38 points against a 25-point limit',
      ', so LunaBot skipped the trade.',
    ],
    summary:
      'The candle rule passed. The observed spread exceeded the saved limit by 13 points, so LunaBot recorded a skip.',
    next: 'Inspect the saved limit and the market before changing any rule.',
  },
  anomaly: {
    title: 'EURUSD · order trace',
    request: 'Did my EURUSD order go through after the reconnect?',
    steps: [
      ['Locate request', 'EURUSD · request 4F2'],
      ['Inspect response', 'Reconnected · response uncertain'],
      ['Check broker records', 'Outcome not yet confirmed'],
      ['Check duplicate guard', 'No automatic repeat request'],
      ['Give next step', 'Reconcile before deciding whether to retry.'],
    ],
    decision: 'VERIFY BEFORE RETRY',
    reply: [
      'The broker response is still uncertain. I cannot confirm a fill or safely repeat the request yet.',
    ],
    summary:
      'A reconnect interrupted the response. Broker orders and positions must be reconciled before the outcome can be stated.',
    next: 'Review reconciliation in Operations. Do not resubmit the same request yet.',
  },
  trade: {
    title: 'XAUUSD · trade idea',
    request: 'Explore an XAUUSD setup and show the risk.',
    steps: [
      ['Check market', 'XAUUSD · M5 · closed candles'],
      ['Review setup', 'Example entry 4,168.20'],
      ['Outline risk', 'Stop 4,164.20 · 4.00 price distance'],
      ['Prepare Scout', 'Illustrative 0.01 lot · review required'],
      ['Give next step', 'Review exact costs and broker checks in LunaBot.'],
    ],
    decision: 'REVIEW A PROPOSAL',
    reply: [
      'Review this example of an ',
      'entry 4,168.20 · stop 4,164.20',
      '. This is only a proposal. No order was sent.',
    ],
    summary:
      'This sample proposal has an entry and stop. Actual size, cost, broker limits and permissions depend on the selected account.',
    next: 'Open the proposal in LunaBot and approve or reject it there.',
  },
};

const byId = (id) => document.getElementById(id);
const tabs = document.querySelectorAll('[data-scenario]');
const stage = byId('stage');
const timeline = document.querySelector('.demo-timeline');
const play = byId('demo-play');
const motion = matchMedia('(prefers-reduced-motion: reduce)');
let current = examples.health;
let count = 0;
let timer;

function draw() {
  const complete = count === current.steps.length;
  byId('demo-request').textContent = current.request;
  byId('demo-title').textContent = current.title;
  byId('demo-answer').textContent = complete
    ? current.reply.join('')
    : count
      ? current.steps[count - 1][1]
      : 'I’ll check the shared Demo account. Let’s review the evidence together.';
  byId('demo-decision').textContent = current.decision;
  byId('demo-insight').textContent = current.summary;
  byId('demo-followup').textContent = current.next;
  document.querySelector('.demo-result').hidden = !complete;
  timeline.replaceChildren(
    ...current.steps.map(([title, result], i) => {
      const item = stage.content.firstElementChild.cloneNode(true);
      item.querySelector('strong').textContent = title;
      item.querySelector('p').textContent = i < count ? result : 'Waiting';
      if (i + 1 === count) item.setAttribute('aria-current', 'step');
      return item;
    }),
  );
  play.hidden = motion.matches;
  play.textContent = timer ? 'Pause' : complete ? 'Replay' : count ? 'Continue' : 'Play walkthrough';
  byId('demo-next').textContent = complete ? 'Restart' : 'Next step';
  byId('demo-status').textContent = complete
    ? 'Finished · No action taken'
    : count
      ? 'Step ' + count + ' of ' + current.steps.length
      : 'Choose Play or Next step to begin.';
  if (!count && motion.matches) byId('demo-status').textContent = 'Choose Next step to begin.';
}
function stop() {
  clearInterval(timer);
  timer = null;
}
function step() {
  count = (count % current.steps.length) + 1;
  if (count === current.steps.length) stop();
  draw();
}
function reset() {
  stop();
  count = 0;
  draw();
}
tabs.forEach((button) =>
  button.addEventListener('click', () => {
    current = examples[button.dataset.scenario];
    tabs.forEach((tab) => tab.setAttribute('aria-pressed', String(tab === button)));
    reset();
  }),
);
byId('demo-next').addEventListener('click', () => {
  stop();
  step();
});
byId('demo-reset').addEventListener('click', reset);
play.addEventListener('click', () => {
  if (timer) {
    stop();
    draw();
  } else {
    timer = setInterval(step, 3000);
    step();
  }
});
motion.addEventListener('change', () => {
  stop();
  draw();
});
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    stop();
    draw();
  }
});
draw();
document.querySelector('.mcp-demo').hidden = false;

for (const button of document.querySelectorAll('[data-copy]')) {
  button.hidden = false;
  button.addEventListener('click', async () => {
    const prompt = byId(button.dataset.copy);
    const status = byId('copy-status');
    button.after(status);
    try {
      await navigator.clipboard.writeText(prompt.textContent);
      status.textContent = 'Copied. Paste into your connected assistant.';
    } catch {
      const selection = getSelection();
      const range = document.createRange();
      range.selectNodeContents(prompt);
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = 'Prompt selected. Use Copy on your device.';
    }
  });
}
