# Character Persona Compiler

Character Persona Compiler 會把經研究整理的角色資料，編譯成可安裝到 ChatGPT、Gemini、Hermes 與 workspace agent 的人格套件。它是靜態建置工具，不是具備長期記憶的 agent runtime。

專案把角色的證據、價值、判斷、語氣與界線保留在單一來源套件中，再輸出為各平台可直接使用的檔案。Holo 與 Maomao 是參考角色包，用來驗證同一套 compiler 能支援不同語言與人格。

English documentation: [README.md](README.md).

## 運作方式

```text
Character research -> Canonical persona -> Platform templates -> Installable bundles
      characters/<id>/             platforms/             dist/<id>/<platform>/
```

`characters/` 是人工維護的來源；`dist/` 是由 compiler 生成的成品，請勿直接修改。

## 目錄結構

```text
characters/   角色包：人格、證據、示例與評測
platforms/    各平台共用 renderer
schemas/      來源檔與輸出 manifest 的 contract
tools/        建置與驗證腳本
docs/         架構與專案計畫（英文）
dist/         生成後、可安裝的成品
AGENTS.md     相容 AI coding agent 的工作指引
```

## 可用角色展示

本 repository 保留角色來源套件與生成後的 bundles，方便檢視、測試，並作為實作範例。

| 角色 | 來源語言 | 輸出語言 | 可用 target |
|---|---|---|---|
| [Holo / 赫蘿](characters/holo/) | 繁體中文 | 繁體中文 | [ChatGPT](dist/holo/chatgpt/)、[Gemini](dist/holo/gemini/)、[Hermes](dist/holo/hermes/)、[Generic](dist/holo/generic/) |
| [Maomao](characters/maomao/) | English | English | [ChatGPT](dist/maomao/chatgpt/)、[Gemini](dist/maomao/gemini/)、[Hermes](dist/maomao/hermes/)、[Generic](dist/maomao/generic/) |

這些角色包是 reference implementations，不是台詞資料庫。證據與 persona 定義刻意
公開，讓 contributor 能檢視角色主張如何成為可安裝的 artifact。

## 建置與驗證

需要 Python 3.11 或更新版本，以及專案所需的 Python dependencies。

```powershell
python tools/build.py --character holo --platform all
python tools/build.py --character maomao --platform all
python tools/validate.py
```

Validator 會檢查 schema、必要檔案、source hash 與生成的 artifacts。

## 使用生成的套件

建置後，從 `dist/<character-id>/` 選擇目標平台：

- **ChatGPT：**Custom GPT 使用 `INSTRUCTIONS.md` 與 `KNOWLEDGE.md`；一般對話可使用 `SESSION_BUNDLE.md`。
- **Gemini：**使用 `GEM_INSTRUCTIONS.md`，並按需要加入同目錄的 knowledge 與 session 檔案。
- **Hermes：**依照 `INSTALL.md`，並使用 `SOUL.md`。
- **Workspace agents：**將 `generic/` 裡的 `AGENTS.md` 與 `CHARACTER_PERSONA.md` 複製到目標 workspace；`CLAUDE.md` 是 Claude Code 的薄轉接入口。

ChatGPT 與 Gemini bundles 都包含 `SMOKE_TEST.md`，供手動驗收使用。

## AI 協作的角色創作

本 repository 的設計可配合 AI coding agent 進行創作。相容的 agent 可讀取
[AGENTS.md](AGENTS.md)、檢視既有角色包、草擬或修訂 persona package、建立 target
bundles，並執行 validation。Codex 是其中一個例子；只要其他 agent 能取得
repository 與這些指引，也能使用相同工作方式。

`AGENTS.md` 是工作指引，不是強制機制。作者仍需對 source material、權利與 consent、
evidence 品質、角色主張與最終的平台測試負責。請將 AI 輸出視為需要 review 的修改，
尤其是證據不完整，或 persona 可能暗示 source 未支持的事實時。

建立新角色時，可要求 agent 依照 `AGENTS.md` 的 package contract 與 quality bar：先
建立 evidence、明確標示不確定性、只修改 `characters/` 與 `platforms/` 內的 source，
再進行 build 與 validation。架構與範圍請參閱英文版 [architecture](docs/ARCHITECTURE.md)
與 [master plan](docs/MASTER_PLAN.md)。
