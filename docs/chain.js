/** A four-block chain with real SHA-256 fingerprints. */
export async function fingerprint(text) {
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(bytes)].map((byte) => byte.toString(16).padStart(2, '0')).join('');
}

const GENESIS = '0'.repeat(64);

export class Chain {
  constructor(records) {
    this.blocks = records.map((data) => ({ data, prev: GENESIS, seal: '' }));
  }

  /** Seal every block from `start` on, each one taking the fingerprint of the block before it. */
  async sealFrom(start) {
    for (let i = start; i < this.blocks.length; i++) {
      this.blocks[i].prev = i ? this.blocks[i - 1].seal : GENESIS;
      this.blocks[i].seal = await this.compute(i);
    }
  }

  compute(i) {
    const { data, prev } = this.blocks[i];
    return fingerprint(`${i}|${prev}|${data}`);
  }

  /** A block is broken when its contents no longer match its seal, or when any block before it is broken. */
  async check() {
    let intact = true;
    const states = [];
    for (let i = 0; i < this.blocks.length; i++) {
      const now = await this.compute(i);
      intact = intact && now === this.blocks[i].seal && this.blocks[i].prev === (i ? this.blocks[i - 1].seal : GENESIS);
      states.push({ now, intact });
    }
    return states;
  }
}
