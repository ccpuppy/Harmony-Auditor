const initSqlJs = require('sql.js');
const fs = require('fs');
const path = require('path');

const dbPath = path.join(__dirname, 'data.db');
let db = null;

async function initDb() {
  const SQL = await initSqlJs();

  try {
    if (fs.existsSync(dbPath)) {
      const buffer = fs.readFileSync(dbPath);
      db = new SQL.Database(buffer);
    } else {
      db = new SQL.Database();
    }
  } catch (e) {
    db = new SQL.Database();
  }

  db.run(`
    CREATE TABLE IF NOT EXISTS knowledge (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      content TEXT NOT NULL,
      tags TEXT DEFAULT '',
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
  `);

  db.run(`
    CREATE TABLE IF NOT EXISTS tasks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      description TEXT DEFAULT '',
      priority TEXT DEFAULT 'medium',
      status TEXT DEFAULT 'todo',
      due_date TEXT,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
  `);

  db.run(`
    CREATE TABLE IF NOT EXISTS chat_history (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      question TEXT NOT NULL,
      answer TEXT,
      learned BOOLEAN DEFAULT 0,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
  `);

  db.run('CREATE INDEX IF NOT EXISTS idx_knowledge_tags ON knowledge(tags)');
  db.run('CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status)');
  db.run('CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority)');

  saveDb();
  return db;
}

function saveDb() {
  if (db) {
    const data = db.export();
    const buffer = Buffer.from(data);
    fs.writeFileSync(dbPath, buffer);
  }
}

function getDb() {
  return db;
}

function queryAll(sql, params = []) {
  const stmt = db.prepare(sql);
  const results = [];
  try {
    const bindParams = params.map(p => p === null ? null : String(p));
    stmt.bind(bindParams);
    while (stmt.step()) {
      results.push(stmt.getAsObject());
    }
  } catch (e) {
    console.error('SQL query error:', e, sql, params);
    throw e;
  } finally {
    stmt.free();
  }
  return results;
}

function queryOne(sql, params = []) {
  const results = queryAll(sql, params);
  return results[0] || null;
}

function runSql(sql, params = []) {
  try {
    const bindParams = params.map(p => p === null ? null : String(p));
    db.run(sql, bindParams);
    saveDb();
    const rowsModified = db.getRowsModified();
    const lastRow = db.exec("SELECT last_insert_rowid() AS id");
    const lastInsertId = lastRow.length > 0 && lastRow[0].values.length > 0 ? lastRow[0].values[0][0] : 0;
    return { lastInsertRowid: lastInsertId, changes: rowsModified };
  } catch (e) {
    console.error('SQL run error:', e, sql, params);
    throw e;
  }
}

module.exports = { initDb, getDb, saveDb, queryAll, queryOne, runSql };