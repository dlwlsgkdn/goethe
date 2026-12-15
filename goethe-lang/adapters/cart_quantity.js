#!/usr/bin/env node
// 장바구니 수량(goethe-lang/docs/proposals/goethe-2-examples/basket/cart_quantity.goethe)의 어댑터 예시(C-18).
//
// 어댑터 프로토콜 jsonl 2(goethe-lang/docs/adapter-protocol.md)로 검사기와 기록 형식 2판의 줄을 주고받는다. 검사기가
// 이 파일을 직접 실행하므로 실행 권한과 첫 줄의 #! 이 있어야 한다. Node.js 의 표준 모듈만 쓴다.
//
//   cd goethe-lang/prototype
//   python3 goethe.py test ../docs/proposals/goethe-2-examples/basket/cart_quantity.goethe \
//       --world ../docs/proposals/goethe-2-examples/basket/basket.world --impl ../adapters/cart_quantity.js
//
// 표준 입력의 줄마다 요청 하나를 읽고 표준 출력에 답 한 줄을 쓴다. 표준 출력에는 답 말고 아무것도 쓰지 않는다
// (찍어 보고 싶은 것은 표준 오류에 쓴다). 표준 입력이 닫히면 끝난다.
'use strict';

const readline = require('readline');

const LIMIT = 5;      // Qty 의 위 한계
const PRICE = 3000;   // 개당 금액(KRW)

let quantity = {};    // 장바구니마다의 수량. reset 이 범위의 값으로 새로 채운다

function updated(cart, q) {
  quantity[cart] = q;
  return [['Updated', {cart: cart, quantity: q, total: q * PRICE}]];
}

// 받은 사건의 줄 하나 → 내보낼 사건들([사건, args]). 값은 이름으로 온다(record.args)
function handle(record) {
  const args = record.args;
  const cart = args.cart;
  const now = quantity[cart];
  switch (record.event) {
    case 'Add':
      return now + args.amount <= LIMIT ? updated(cart, now + args.amount) : [['Refused', {cart: cart}]];
    case 'Remove':
      return args.amount <= now ? updated(cart, now - args.amount) : [['Refused', {cart: cart}]];
    case 'Clear':
      return updated(cart, 0);
    default:
      return [];
  }
}

function answer(msg) {
  switch (msg.op) {
    case 'reset':
      quantity = {};
      for (const [cart, fields] of Object.entries(msg.world.Cart)) {
        // 범위 파일에 적지 않은 (changes) 수 필드는 0 이다(docs/guide-ai.md 5절의 범위 표)
        quantity[cart] = 'quantity' in fields ? fields.quantity : 0;
      }
      return {v: 2, op: 'reset'};
    case 'handle': {
      const rec = msg.record;
      // 내보낸 줄의 seq 는 받은 줄의 seq 에 1, 2, … 를 더한 수이고 t 는 받은 줄의 t 다
      const records = handle(rec).map(([event, args], i) =>
        ({v: 2, seq: rec.seq + i + 1, t: rec.t, dir: 'out', event: event, args: args}));
      return {v: 2, op: 'handle', records: records};
    }
    case 'observe':
      return {v: 2, op: 'observe', state: {'Cart.quantity': Object.assign({}, quantity)}};
    default:
      throw new Error('모르는 요청: ' + msg.op);
  }
}

const lines = readline.createInterface({input: process.stdin, crlfDelay: Infinity});
lines.on('line', (line) => {
  process.stdout.write(JSON.stringify(answer(JSON.parse(line))) + '\n');
});
