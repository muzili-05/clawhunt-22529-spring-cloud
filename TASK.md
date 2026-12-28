# 校园实验设备预约：Spring Cloud 微服务跨端适配

## 业务背景
校内虚构实验室已有桌面端设备查询页面。预约人员希望在手机浏览器也能查看空闲时间并预约，同时桌面浏览器继续支持原来的查询场景；所有终端使用同一服务端预约数据，避免两人抢占同一设备时段。数据完全虚构，不需要账号、真实身份或外部服务。

## 初始工程与任务
从 `initial/` 开始。独立启动 Gateway、catalog-service、booking-service、Vue 3 前端，检查现有桌面查询和测试数据。保留现有模块关系、设备标识、日期筛选与 API 契约，补全预约后端与适合手机的界面；不改变题目数据，不将答案写死到界面，也不修改独立 verifier 来通过验收。允许采用不同的正确实现。

### 功能要求
1. 日期查询：显示设备 ID/名称和各时间段是否可预约；保留日期切换和桌面查询能力。
2. 设备预约：在桌面和移动布局均可选择日期、设备、时间段并提交；通过 Gateway 接口持久化实际预约，展示成功或具体错误。移动端 390px 宽时正常使用，无页面横向溢出。
3. 一致性：两个独立浏览器会话通过刷新可看到最新占用。已被预约的时段不可重复预约；两个并发请求只允许一个成功。
4. 错误恢复：过期选择被别人预约时，显示冲突提示并刷新空闲列表；网络失败保留用户选择，允许重试。输入异常及设备不存在应返回约定状态码。
5. 保留现有功能：正常桌面查询、日期筛选、其他设备/日期的空闲状态不可受到无关预约影响。

## API contract
All public endpoints are routed through Spring Cloud Gateway. JSON keys are stable; IDs can be any nonempty unique string or number.

- `GET /api/equipment?date=2030-05-10` -> HTTP 200, `{"data":[{"id":"microscope-01","name":"...","slots":[{"time":"09:00","available":false}]}]}` (all three known devices and four time slots in actual response).
- `GET /api/reservations?date=2030-05-10` -> HTTP 200, `{"data":[{"id":"...","deviceId":"microscope-01","date":"2030-05-10","slot":"09:00"}]}`.
- `POST /api/reservations` body `{"deviceId":"microscope-01","date":"2030-05-12","slot":"10:00"}` -> HTTP 201, `{"data":{"id":"...","deviceId":"microscope-01","date":"2030-05-12","slot":"10:00"}}`.
- Invalid/missing fields, malformed or out-of-range date, or unavailable configured slot -> 400. Unknown device -> 404. Already reserved slot -> 409 (no additional record). No requirement on precise error message bytes; the JSON response must contain a meaningful nonempty message, detail or error field.

## Deterministic fixture
Dates 2030-05-01 through 2030-05-31 inclusive (fixed exercise dates independent of real clock); devices `microscope-01`, `oscilloscope-01`, `laser-01`; daily slots `09:00`, `10:00`, `11:00`, `14:00`. On clean start, the microscope is already reserved at 09:00 on 2030-05-10 only; all other slot tuples are available. A fresh isolated database must be used before full acceptance; do not run against real or shared user data.

## Interaction contract
Accessible controls: Date, Equipment, Time slot, Refresh, Book. The availability board and reservation list must have independently accessible regions (e.g. Availability and Reservations, or the provided Chinese equivalents), and successful booking must have a visible status notification. These are observable interaction contracts, not prescribed markup or exact pixel styling. Use native date/select controls or provide equivalent observable behavior and adapt the verifier only with independently documented contract approval. In the supplied exercise, occupied slot options are disabled. User-visible conflict/network errors use an alert. Browser verification exercises the actual served frontend and real API, not a mocked successful response. Visual design has freedom; exact pixel match or CSS implementation is not required.

## Acceptance method
Run independent verifier against the initial workspace with baseline-only mode (expected pass); full acceptance against initial should fail the missing behavior. Run full API and UI verification against clean reference. Test negative variants that pretend success or implement only desktop, and another correct implementation preserving the contract. See verifier README for commands and actual evidence. A screenshot alone is not acceptance. Code must build, start independently, and keep prior functionality.

## Out of scope
Real campus systems, personal identity, authentication/SSO, payments, push notification, production deployment, external paid APIs, real equipment control.
