// Minimal logger
const LogLevel = { INFO: 'INFO', WARN: 'WARN', ERROR: 'ERROR' };
function log(level, message, data = null) {
  const timestamp = new Date().toISOString();
  const base = `[${timestamp}] [${level}] ${message}`;
  if (data) console.log(base, JSON.stringify(data, null, 2)); else console.log(base);
}
module.exports = { info: (m,d)=>log(LogLevel.INFO,m,d), warn: (m,d)=>log(LogLevel.WARN,m,d), error: (m,d)=>log(LogLevel.ERROR,m,d) };