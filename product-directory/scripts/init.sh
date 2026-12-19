#!/usr/bin/env bash
# init.sh —— 一条命令把「智能体组织操作系统」的全部模板复制到一个项目里，并建好目录。
#
# 用法：
#   bash scripts/init.sh <目标项目目录> [--lang zh|en] [--force] [--date YYYY-MM-DD]
#
#   <目标项目目录>   你的项目根目录。不存在会自动创建。
#   --lang zh|en     模板语言：zh 复制 templates/ 里的中文模板（默认），en 复制 en/templates/ 里的英文模板。
#                    也可以写成 --lang=en。选了 en，本脚本的提示也用英文。
#   --force          覆盖已存在的同名文件（默认不覆盖，跳过并报告）。
#   --date YYYY-MM-DD  每日日志的日期，默认今天（本地日期）。
#   -h, --help       显示本说明。
#
# 复制对照（两种语言的目录结构相同）：
#   [en/]templates/AGENTS.md                      -> AGENTS.md
#   [en/]templates/handoff.md                     -> docs/handoff.md
#   [en/]templates/role-card.md                   -> docs/roles/role-card.md（空白角色卡，按成员改名复制）
#   [en/]templates/decisions.md                   -> memory/decisions.md
#   [en/]templates/daily-log.md                   -> logs/YYYY-MM-DD.md（填上日期）
#   [en/]templates/ISSUE_TEMPLATE/task.md         -> .github/ISSUE_TEMPLATE/task.md
#   [en/]templates/ISSUE_TEMPLATE/decision.md     -> .github/ISSUE_TEMPLATE/decision.md
#   [en/]templates/github/pull_request_template.md -> .github/pull_request_template.md
#   [en/]templates/labels.md                      -> .github/labels.md
#   另建空目录 issues/（不用 GitHub 时放 issues/NNN-任务名.md）
#
# 只用 bash 和常见命令，不需要额外依赖，不联网，不执行 git。
# 退出码：0 成功；1 参数或环境错误。

set -euo pipefail

usage_en() {
  cat <<'EOF_HELP'
init.sh - copy all Agent Organization OS templates into a project and create the directories, in one command.

Usage:
  bash scripts/init.sh <target-project-dir> [--lang zh|en] [--force] [--date YYYY-MM-DD]

  <target-project-dir>  Your project root. It is created if it doesn't exist.
  --lang zh|en          Template language: zh copies the Chinese templates in templates/ (default);
                        en copies the English templates in en/templates/. --lang=en also works.
                        With en, this script's own messages are in English too.
  --force               Overwrite files that already exist (by default they are left alone, skipped, and reported).
  --date YYYY-MM-DD     Date for the daily log; defaults to today (local date).
  -h, --help            Show this help.

What goes where (same for both languages):
  [en/]templates/AGENTS.md                      -> AGENTS.md
  [en/]templates/handoff.md                     -> docs/handoff.md
  [en/]templates/role-card.md                   -> docs/roles/role-card.md (blank role card; copy and rename it per member)
  [en/]templates/decisions.md                   -> memory/decisions.md
  [en/]templates/daily-log.md                   -> logs/YYYY-MM-DD.md (with the date filled in)
  [en/]templates/ISSUE_TEMPLATE/task.md         -> .github/ISSUE_TEMPLATE/task.md
  [en/]templates/ISSUE_TEMPLATE/decision.md     -> .github/ISSUE_TEMPLATE/decision.md
  [en/]templates/github/pull_request_template.md -> .github/pull_request_template.md
  [en/]templates/labels.md                      -> .github/labels.md
  Also creates an empty issues/ directory (for issues/NNN-task-name.md when you don't use GitHub).

Uses only bash and common commands. No extra dependencies, no network access, no git commands.
Exit codes: 0 success; 1 invalid arguments or environment problem.
EOF_HELP
}

usage() {
  if [ "${LANG_OPT:-zh}" = "en" ]; then
    usage_en
  else
    sed -n '2,27p' "$0" | sed 's/^# \{0,1\}//'
  fi
}

# 提示语言跟随 --lang（默认中文）。先扫一遍参数，这样 --help 和参数错误也能用对应语言。
LANG_OPT="zh"
prev=""
for a in "$@"; do
  case "$a" in
    --lang=*) LANG_OPT="${a#--lang=}" ;;
    *) [ "$prev" = "--lang" ] && LANG_OPT="$a" ;;
  esac
  prev="$a"
done
case "$LANG_OPT" in
  zh|en) ;;
  *) echo "错误：--lang 只支持 zh 或 en，收到：$LANG_OPT" >&2
     echo "Error: --lang only accepts zh or en, got: $LANG_OPT" >&2
     exit 1 ;;
esac

# say <中文> <英文>
say() {
  if [ "$LANG_OPT" = "en" ]; then echo "$2"; else echo "$1"; fi
}

die() {
  if [ "$LANG_OPT" = "en" ]; then echo "Error: $2" >&2; else echo "错误：$1" >&2; fi
  exit 1
}

TARGET=""
FORCE=0
LOG_DATE=""

while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --lang)
      [ $# -ge 2 ] || die "--lang 后面要写 zh 或 en" "--lang needs a value: zh or en"
      shift 2 ;;
    --lang=*) shift ;;
    --force) FORCE=1; shift ;;
    --date)
      [ $# -ge 2 ] || die "--date 后面要写日期，例如 --date 2026-01-01" "--date needs a date, for example --date 2026-01-01"
      LOG_DATE="$2"; shift 2 ;;
    --date=*) LOG_DATE="${1#--date=}"; shift ;;
    --) shift; break ;;
    -*) die "不认识的参数：$1（用 --help 看用法）" "unknown option: $1 (see --help)" ;;
    *)
      [ -z "$TARGET" ] || die "只能给一个目标目录，多出来的是：$1" "only one target directory is allowed; extra argument: $1"
      TARGET="$1"; shift ;;
  esac
done

[ -n "$TARGET" ] || { usage >&2; die "请给出目标项目目录" "please give the target project directory"; }

if [ -n "$LOG_DATE" ]; then
  [[ "$LOG_DATE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || die "--date 格式应为 YYYY-MM-DD，收到：$LOG_DATE" "--date must be YYYY-MM-DD, got: $LOG_DATE"
else
  LOG_DATE="$(date +%F)"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ "$LANG_OPT" = "en" ]; then
  SRC="$SCRIPT_DIR/../en/templates"
else
  SRC="$SCRIPT_DIR/../templates"
fi
[ -d "$SRC" ] || die "找不到模板目录：$SRC" "template directory not found: $SRC"

if [ -e "$TARGET" ] && [ ! -d "$TARGET" ]; then
  die "目标已存在但不是目录：$TARGET" "target exists but is not a directory: $TARGET"
fi
mkdir -p "$TARGET"
TARGET="$(cd "$TARGET" && pwd)"

created_dirs=0
added=0
overwritten=0
skipped=0

ensure_dir() {
  local d="$TARGET/$1"
  if [ -d "$d" ]; then
    return 0
  fi
  mkdir -p "$d"
  say "  [建目录] $1/" "  [mkdir]  $1/"
  created_dirs=$((created_dirs + 1))
}

# copy_one <模板相对路径> <目标相对路径>
copy_one() {
  local from="$SRC/$1" to="$TARGET/$2"
  [ -f "$from" ] || die "缺少模板：$from" "missing template: $from"
  if [ -e "$to" ]; then
    if [ "$FORCE" -eq 1 ]; then
      cp "$from" "$to"
      say "  [覆盖]   $2" "  [overwritten] $2"
      overwritten=$((overwritten + 1))
    else
      say "  [跳过]   $2（已存在，未改动；要覆盖请加 --force）" "  [skipped] $2 (already exists, left unchanged; add --force to overwrite)"
      skipped=$((skipped + 1))
    fi
    return 0
  fi
  cp "$from" "$to"
  say "  [新增]   $2" "  [added]  $2"
  added=$((added + 1))
}

say "初始化：$TARGET" "Initializing: $TARGET"
say "模板来源：$SRC" "Templates from: $SRC"

for d in docs docs/roles memory logs .github .github/ISSUE_TEMPLATE issues; do
  ensure_dir "$d"
done

copy_one "AGENTS.md" "AGENTS.md"
copy_one "handoff.md" "docs/handoff.md"
copy_one "role-card.md" "docs/roles/role-card.md"
copy_one "decisions.md" "memory/decisions.md"

# 每日日志：复制模板，并把标题里的 YYYY-MM-DD 换成日期
daily_to="logs/$LOG_DATE.md"
if [ -e "$TARGET/$daily_to" ] && [ "$FORCE" -ne 1 ]; then
  say "  [跳过]   $daily_to（已存在，未改动；要覆盖请加 --force）" "  [skipped] $daily_to (already exists, left unchanged; add --force to overwrite)"
  skipped=$((skipped + 1))
else
  existed=0
  [ -e "$TARGET/$daily_to" ] && existed=1
  sed "1s/YYYY-MM-DD/$LOG_DATE/" "$SRC/daily-log.md" > "$TARGET/$daily_to"
  if [ "$existed" -eq 1 ]; then
    say "  [覆盖]   $daily_to" "  [overwritten] $daily_to"
    overwritten=$((overwritten + 1))
  else
    say "  [新增]   $daily_to" "  [added]  $daily_to"
    added=$((added + 1))
  fi
fi

copy_one "ISSUE_TEMPLATE/task.md" ".github/ISSUE_TEMPLATE/task.md"
copy_one "ISSUE_TEMPLATE/decision.md" ".github/ISSUE_TEMPLATE/decision.md"
copy_one "github/pull_request_template.md" ".github/pull_request_template.md"
copy_one "labels.md" ".github/labels.md"

echo
say "完成：新建目录 $created_dirs 个，新增文件 $added 个，覆盖 $overwritten 个，跳过 $skipped 个。" \
    "Done: $created_dirs directories created, $added files added, $overwritten overwritten, $skipped skipped."
if [ "$skipped" -gt 0 ]; then
  say "已存在的文件都没有改动。" "Files that already existed were left unchanged."
fi
say "下一步：打开 AGENTS.md 填项目信息和角色表；按 docs/roles/role-card.md 给每个成员写角色卡。" \
    "Next: open AGENTS.md and fill in the project details and role table; use docs/roles/role-card.md as the basis for one role card per member."
