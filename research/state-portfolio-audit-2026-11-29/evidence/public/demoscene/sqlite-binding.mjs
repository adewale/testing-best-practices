// Small translation layer for the Drizzle statements the scheduled planner uses.
// Production queries supply the tables, predicates, values and ordering. SQLite
// executes each statement against the repository's own migrated schema.
const tableName = Symbol("tableName");
const quote = (identifier) => '"' + identifier.replaceAll('"', '""') + '"';

export function text(name) {
  const column = {
    sql: quote(name),
    notNull() { return this; },
    primaryKey() { return this; },
    default() { return this; },
    references() { return this; },
  };
  return column;
}
export const integer = text;
export function sqliteTable(name, columns) {
  Object.defineProperty(columns, tableName, { value: quote(name) });
  return columns;
}

export function eq(column, value) {
  return { sql: column.sql + " = ?", args: [value] };
}
export function lte(column, value) {
  return { sql: column.sql + " <= ?", args: [value] };
}
export function isNotNull(column) {
  return { sql: column.sql + " IS NOT NULL", args: [] };
}
export function inArray(column, values) {
  const placeholders = values.map(() => "?").join(", ");
  return { sql: column.sql + " IN (" + placeholders + ")", args: values };
}
export function and(...parts) {
  return {
    sql: parts.map((part) => "(" + part.sql + ")").join(" AND "),
    args: parts.flatMap((part) => part.args),
  };
}
function projection(columns) {
  return Object.entries(columns)
    .map(([alias, column]) => column.sql + " AS " + quote(alias))
    .join(", ");
}

class Statement {
  constructor(database, sql, args = []) {
    this.database = database;
    this.sql = sql;
    this.args = args;
  }
  where(condition) {
    this.sql += " WHERE " + condition.sql;
    this.args.push(...condition.args);
    return this;
  }
  orderBy(...columns) {
    this.sql += " ORDER BY " + columns.map((column) => column.sql).join(", ");
    return this;
  }
  limit(n) {
    this.sql += " LIMIT ?";
    this.args.push(n);
    return this;
  }
  returning(columns) {
    this.sql += " RETURNING " + projection(columns);
    return this;
  }
  then(resolve, reject) {
    return Promise.resolve()
      .then(() => this.database.prepare(this.sql).all(...this.args))
      .then(resolve, reject);
  }
}

export function drizzle(database) {
  return {
    select(fields) {
      return {
        from(table) {
          const sql = "SELECT " + projection(fields ?? table) + " FROM " + table[tableName];
          return new Statement(database, sql);
        },
      };
    },
    insert(table) {
      return {
        values(values) {
          const columns = Object.keys(values).map((key) => table[key].sql);
          const placeholders = columns.map(() => "?");
          const sql = "INSERT INTO " + table[tableName] + " (" + columns.join(", ")
            + ") VALUES (" + placeholders.join(", ") + ")";
          return new Statement(database, sql, Object.values(values));
        },
      };
    },
    delete(table) {
      return new Statement(database, "DELETE FROM " + table[tableName]);
    },
  };
}

// The migrated SQL defines indexes and constraints. The remaining imports are
// used on other paths, and reaching any of them would invalidate this replay.
function outOfScope() { throw new Error("Unexpected off-path dependency call"); }
export {
  outOfScope as count, outOfScope as desc, outOfScope as gt, outOfScope as index,
  outOfScope as notInArray, outOfScope as or, outOfScope as parse,
  outOfScope as primaryKey, outOfScope as uniqueIndex,
};
