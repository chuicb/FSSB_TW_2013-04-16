/**
 * 最小記憶體資料層（之後可換成 SQLite）。
 *
 * 目前只放「角色」——1101/1103 需要的欄位就是 CHARACTER_BLOCK 那幾個。
 */
export interface Character {
  id: number;
  name: string;
  level: number;
  exp: number;
  /** 對應原版 v33（sub_579380 的職業/型別參數） */
  klass: number;
  /** 對應原版 v39（外觀 id） */
  look: number;
  x: number;
  y: number;
  money: number;
  cash: number;
}

export interface Account {
  id: number;
  name: string;
  characters: Character[];
}

const accounts = new Map<number, Account>();

/** 測試用預設帳號（實機接資料庫後刪掉）。 */
export function seed(): void {
  if (accounts.size) return;
  accounts.set(1, {
    id: 1,
    name: 'tester',
    characters: [
      { id: 101, name: 'PG一號', level: 12, exp: 3400, klass: 1, look: 3, x: 10.5, y: -4.25, money: 12000, cash: 5 },
      { id: 102, name: 'SG二號', level: 30, exp: 99000, klass: 2, look: 7, x: 0, y: 0, money: 5500, cash: 0 },
    ],
  });
}

export function getAccount(id: number): Account | undefined {
  seed();
  return accounts.get(id);
}

export function addCharacter(accountId: number, c: Omit<Character, 'id'>): Character {
  const acc = getAccount(accountId);
  if (!acc) throw new Error(`no account ${accountId}`);
  const id = 100 + acc.characters.length + 1;
  const ch: Character = { id, ...c };
  acc.characters.push(ch);
  return ch;
}

/** 目前連線選到的角色（key 用 socket id）。 */
export const selected = new Map<string, Character>();
