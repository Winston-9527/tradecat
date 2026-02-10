module.exports = {
  apps: [{
    name: 'tradecat-mcp-server',
    script: './dist/index.js',
    cwd: '/home/siyuan/tradecat/mcp-server',
    instances: 1,
    exec_mode: 'fork',
    max_memory_restart: '1G',
    env: {
      NODE_ENV: 'production',
    },
    env_development: {
      NODE_ENV: 'development',
    },
    log_file: './logs/mcp-server.log',
    out_file: './logs/mcp-server-out.log',
    error_file: './logs/mcp-server-error.log',
    log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
    merge_logs: true,
    autorestart: true,
    restart_delay: 3000,
    max_restarts: 10,
    min_uptime: '10s',
    kill_timeout: 5000,
    listen_timeout: 10000,
    source_map_support: true,
    node_args: '--enable-source-maps',
  }],
};
