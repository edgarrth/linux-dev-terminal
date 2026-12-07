-- Editor AXiZ: datos aislados (NVIM_APPNAME=axiz-nvim); sintaxis nativa hasta ejecutar axiz ide setup.
vim.g.mapleader = " "
vim.g.maplocalleader = "\\"
vim.g.lazyvim_python_lsp = "basedpyright"
local options = {}
local raw = vim.env.AXIZ_EDITOR_OPTIONS
if raw and raw ~= "" then
  local ok, decoded = pcall(vim.json.decode, raw)
  if ok and type(decoded) == "table" then options = decoded end
end
vim.g.autoformat = options.format_on_save == true
vim.opt.number = true
vim.opt.relativenumber = true
vim.opt.termguicolors = true
vim.opt.exrc = false
vim.opt.expandtab = true
vim.opt.shiftwidth = options.indent or 4
vim.opt.tabstop = options.indent or 4
vim.opt.signcolumn = "yes"
vim.opt.cursorline = true
vim.opt.list = true
vim.opt.listchars = { tab = "» ", trail = "·", nbsp = "␣" }
vim.opt.wrap = false
vim.opt.undofile = true
vim.cmd("syntax enable")
vim.cmd("filetype plugin indent on")
vim.filetype.add({ extension = { properties = "jproperties" } })
local lazy_path = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
if vim.fn.isdirectory(lazy_path) == 0 then
  vim.cmd.colorscheme("habamax")
  vim.schedule(function() vim.notify("IDE: axiz ide setup para instalar LazyVim y sus extensiones") end)
  return
end
if vim.fn.has("nvim-0.11.2") ~= 1 then
  vim.notify("LazyVim requiere Neovim >= 0.11.2", vim.log.levels.WARN)
  return
end
vim.opt.rtp:prepend(lazy_path)
local languages = {}
for _, name in ipairs(options.languages or {}) do languages[name] = true end
local extras = {
  java = "java", python = "python", angular = "angular", typescript = "typescript",
  yaml = "yaml", json = "json", docker = "docker", terraform = "terraform",
  helm = "helm", sql = "sql", toml = "toml", markdown = "markdown",
  go = "go", rust = "rust", dotnet = "dotnet",
}
local spec = { { "LazyVim/LazyVim", import = "lazyvim.plugins" },
  { import = "lazyvim.plugins.extras.dap.core" },
  { import = "lazyvim.plugins.extras.test.core" },
  { import = "lazyvim.plugins.extras.editor.neo-tree" },
  { import = "lazyvim.plugins.extras.editor.aerial" },
}
for name, extra in pairs(extras) do
  if languages[name] then table.insert(spec, { import = "lazyvim.plugins.extras.lang." .. extra }) end
end
-- Se usa el Python del entorno elegido en el workspace, no un intérprete global.
local python = vim.env.AXIZ_PROJECT_PYTHON
local servers = {}
for name, server in pairs({ html = "html", css = "cssls", scss = "cssls", bash = "bashls", xml = "lemminx" }) do
  if languages[name] then servers[server] = {} end
end
if languages.python and python and python ~= "" and vim.fn.executable(python) == 1 then
  servers.basedpyright = { settings = { python = { pythonPath = python } } }
end
local parsers = {}
for _, name in ipairs({ "html", "css", "scss", "bash", "xml" }) do
  if languages[name] then table.insert(parsers, name) end
end
local colorscheme = vim.env.AXIZ_THEME == "tokyo-night" and "tokyonight" or "catppuccin-mocha"
vim.list_extend(spec, {
  { "catppuccin/nvim", name = "catppuccin", opts = {
    flavour = "mocha",
    color_overrides = vim.env.AXIZ_THEME == "axiz-dark" and { mocha = { base = "#121722", mantle = "#0d111b", crust = "#090c12", text = "#e1e6f0", mauve = "#a9a4ff", green = "#8fd6a8", red = "#ff6474" } } or {},
  } },
  { "LazyVim/LazyVim", opts = { colorscheme = colorscheme } },
  { "nvim-treesitter/nvim-treesitter", opts = { ensure_installed = parsers } },
  { "neovim/nvim-lspconfig", opts = { servers = servers } },
  { "snacks.nvim", opts = { indent = { enabled = options.indent_guides ~= false } } },
  { "HiPhish/rainbow-delimiters.nvim", event = "VeryLazy" },
  { "sindrets/diffview.nvim", cmd = { "DiffviewOpen", "DiffviewFileHistory", "DiffviewClose" } },
  { "christoomey/vim-tmux-navigator", keys = { "<C-h>", "<C-j>", "<C-k>", "<C-l>" } },
})
-- Plugins adicionales: nombres en el JSON local de confianza, nunca código del proyecto.
for _, plugin in ipairs(options.extra_plugins or {}) do
  if type(plugin) == "string" and plugin:match("^[%w_.-]+/[%w_.-]+$") then
    table.insert(spec, { plugin })
  end
end
require("lazy").setup({ spec = spec, defaults = { lazy = false, version = false },
  lockfile = vim.fn.stdpath("state") .. "/lazy-lock.json",
  checker = { enabled = false }, change_detection = { notify = false },
  local_spec = false,
})
vim.g.autoformat = options.format_on_save == true
vim.opt.shiftwidth = options.indent or 4
vim.opt.tabstop = options.indent or 4
vim.keymap.set("n", "<leader>e", "<cmd>Neotree toggle<cr>", { desc = "Explorer" })
vim.keymap.set("n", "<leader>cs", "<cmd>AerialToggle<cr>", { desc = "Symbols" })
vim.keymap.set("n", "<leader>gd", "<cmd>DiffviewOpen<cr>", { desc = "Git diff" })
