# 企业AI培训与课程回放平台开发实施方案

## 文档信息

| 项目 | 内容 |
|---|---|
| 状态 | 建设中：阶段F与阶段G首期已完成本地实现，待测试环境验收 |
| 版本 | V1.1 |
| 日期 | 2026-08-04 |
| 关联文档 | PRD、开发架构、验收方案 |
| 适用范围 | 第一版响应式网站 |

## 1. 交付目标

开发一套“AI培训官网 + 学员视频回放中心”，包含：

- 面向访客的官网、课程介绍、企业培训咨询和个人在线购课。
- 面向学员的课程认领、我的课程、视频回放、观看进度和个人实践清单。
- 面向运营的课程、学员、订单、退款、发票、企业线索和批量开课后台。
- 支撑微信支付、支付宝支付、腾讯云点播、短信、邮件和Google登录的外部适配器。

本方案不承诺工期、人数或完成百分比。研发排期需要在团队、环境和供应商账号确认后另行制定。

## 2. 需求与技术基线

研发以以下文档作为事实基线：

1. PRD-企业AI培训与课程回放平台.md。
2. ARCHITECTURE-企业AI培训与课程回放平台.md。
3. ACCEPTANCE-PLAN-企业AI培训与课程回放平台.md。

发生冲突时：

- 产品行为以已评审PRD为准。
- 模块和数据一致性以已评审架构为准。
- 是否通过以验收方案和真实测试证据为准。
- 不允许通过代码实现默默改变业务规则。

## 3. 技术实现基线

| 层级 | 方案 |
|---|---|
| 前端 | Next.js、React、JavaScript |
| 后端 | Python、Django、Django REST Framework |
| 数据库 | MySQL 8 |
| 缓存与任务 | Redis、Celery |
| 视频 | 腾讯云点播、HLS、CDN、短时播放签名 |
| 支付 | 微信支付、支付宝支付 |
| 认证 | 手机验证码、邮箱密码、Google OAuth |
| 部署 | 容器化，具体云环境待定 |

后端采用模块化单体。MySQL保存身份、交易、授权和学习事实。Redis不保存不可恢复的课程权益。

## 4. 研发工作流

### 4.1 评审与变更

每一项功能进入开发前必须满足：

- 对应PRD条款明确。
- 对应页面或交互已在原型中确认，或明确不需要原型。
- 接口输入、输出、错误码和权限明确。
- 数据状态、幂等规则和异常恢复明确。
- 验收用例已存在。

需求变更先修改文档，再修改实现。新增功能必须标记为P0、P1或第二版。

### 4.2 开发完成定义

一个功能只有同时满足以下条件才算完成：

- 实现与已确认需求一致。
- 数据迁移可以在空库和已有数据环境执行。
- 模块、接口和端到端测试通过。
- 权限、审计、异常和重试场景通过。
- 用户可见文案和错误提示完成。
- 监控、日志和必要告警完成。
- 验收证据可追溯。

## 5. 实施顺序

### 阶段A：产品与体验定稿

**输出**

- 官网、课程详情、登录、支付、学习中心、播放器、企业咨询和后台原型。
- 手机与桌面响应式规则。
- 页面状态：加载、空数据、成功、失败、无权限。
- 首页设计方案选择记录。

**进入下一阶段条件**

- 原型关键流程评审通过。
- 品牌占位、首发课程和核心文案可用于开发。

### 阶段B：工程基础

**后端**

- 创建Django项目和模块目录。
- 配置MySQL、Redis、Celery和环境变量。
- 建立统一错误响应、日志关联编号和审计基础。
- 建立数据库迁移、测试数据库和种子数据策略。

**前端**

- 创建Next.js项目。
- 建立公开官网、认证、学习中心和后台路由分区。
- 建立响应式布局、设计令牌、表单和反馈组件。
- 建立同域接口请求、会话和错误处理。

**退出条件**

- 本地开发环境可以一条命令启动。
- 前后端健康检查、数据库迁移和基础CI通过。
- 不包含真实密钥或个人数据。

### 阶段C：身份、课程与授权骨架

**身份**

- 内部用户模型。
- 手机号、邮箱和Google身份模型。
- 手机验证码登录。
- 邮箱注册、验证、登录和密码重置。
- 身份冲突、账号禁用和设备模型。

**课程**

- 一级分类。
- 课程、章节、课时、试看、上下架和排序。
- 首发课程初始化数据。

**授权**

- 多来源CourseGrant账本。
- 有效课程权限计算。
- 待认领身份和180天过期。
- 来源精确撤销。

**退出条件**

- 手机和邮箱均能创建唯一用户。
- 身份冲突不会自动合并。
- 多来源授权及精确撤销测试通过。

### 阶段D：交易与个人购课

**交易**

- 免费领取和0元订单。（已完成）
- 付费订单。
- 微信与支付宝支付适配器。
- 服务端回调验签、金额校验和事件幂等。
- 支付成功授予课程权限。
- 支付成功但授权失败的持久补偿。

**前端**

- 课程详情。
- 完整20分钟体验课。
- 订单确认。
- 支付状态和开课状态。
- 我的订单。

**退出条件**

- 重复支付回调不重复授权。
- 前端伪造支付成功不能开课。
- 支付完成后可以进入我的课程。

### 阶段E：视频与学习中心

**当前实现状态（未部署）**

- 已创建视频资产、字幕、断点续播/去重观看区间、个人实践清单的Django模型与迁移。
- 已提供播放、进度、课程目录和实践清单接口；正式课时校验有效授权，试看课时可公开请求播放信息。
- 已实现学习中心、课程目录与播放器页面；HLS播放器按需加载`hls.js`，正式课时展示缓慢移动的“昵称 + 脱敏邮箱”水印，前端在每15秒、暂停、播放结束和页面离开时提交观看区间。
- 当前播放适配器默认不签发地址；腾讯云点播上传凭证、转码回调和短时播放签名仍待真实账号联调。未关联已就绪视频资产时，页面明确显示“视频待上传”。
- 飞书课件已在飞书维护，按首版范围不在本平台展示或存储链接。

**视频**

- 腾讯云上传凭证和转码状态。
- HLS播放和短时播放签名。
- 授权校验、试看策略和动态水印。
- SRT/VTT字幕。

**学习**

- 我的课程。
- 课程目录和课时状态。
- 播放心跳、观看区间合并和断点续播。
- 90%去重覆盖标记已观看。
- 简短实践目标和个人待办。

**退出条件**

- 未授权用户无法获得正式课时播放凭证。
- 拖动或重复播放不能虚增观看覆盖率。
- 手机和微信内置浏览器的播放链路通过。

**剩余验收**

- 前两项已有接口回归测试；仍需在接入腾讯云测试视频后，用手机和微信内置浏览器完成真实播放链路验收。

### 阶段F：存量学员批量开课

**当前实现状态（本地分支，待部署验收）**

- 已提供仅限运营人员访问的`.xlsx`模板下载；表头固定为`姓名`、`手机号`、`邮箱`，手机号或邮箱至少填写一项。
- 已实现“选择一门或多门已发布课程 → 上传 → 预览 → 明确执行”的流程；一个批次内所有学员共享同一课程集合和有效期（留空为永久）。
- 预览只保存批次、来源文件名、SHA-256摘要、行级校验结果和课程集合，不保存原始Excel，也不会创建`CourseGrant`。
- 已实现姓名/手机号/邮箱格式校验、文件内手机号或邮箱重复识别、已验证身份匹配，以及手机号和邮箱命中不同账号时的身份冲突拦截。
- 已注册且命中一个账号的学员直接授权；未注册学员按其填写的每个身份分别创建180天待认领授权；同一批次再次执行使用稳定幂等键，不重复创建授权。
- 已实现仅超级管理员可用的按批次撤销，且必须填写原因；撤销只作用于该批次关联的有效或待认领授权，不影响购买、免费领取、管理员赠送或其他批次来源。
- 通知目前仅把已执行行标记为`pending`待发送，不调用短信或邮件服务，也不显示为“已通知”。

**首期接口契约**

- `GET /api/ops/grant-batches/template/`：下载Excel模板。
- `POST /api/ops/grant-batches/preview/`：创建预览；`multipart`字段为`name`、`course_ids`（JSON数组）、`file`、可选`valid_until`。
- `POST /api/ops/grant-batches/{id}/execute/`：显式执行预览批次；普通运营员可执行。
- `POST /api/ops/grant-batches/{id}/revoke/`：按批次撤销；仅超级管理员，JSON字段`reason`必填。
- `GET /api/ops/grant-batches/`、`GET /api/ops/grant-batches/{id}/`：批次历史和行级结果。

**退出条件**

- 重复批次不会重复授权。
- 手机和邮箱命中不同账号时转人工。
- 批次撤销不影响网站购买或其他来源授权。
- 在测试环境完成浏览器验收、真实MySQL迁移和权限回归。

### 阶段G：企业获客与运营后台

**企业咨询**

- 官网咨询表单。
- 验证码、限频、隐私同意和来源追踪。
- 待联系、跟进中、已成交、已关闭。
- 负责人、下次跟进、备注、逾期和CSV导出。

**运营能力**

- **首期已实现（本地分支，待部署验收）**：独立Next.js入口`/ops`，后端按`is_staff`保护；批量开课、批次历史/详情，以及课程、学员、授权查询。
- `/ops`继承全站深浅色和中英文偏好；非工作人员只能看到无权限状态，前端不暴露Django Admin入口。
- 超级管理员（`is_superuser`）能撤销批次；普通运营员仅可预览、执行和查询。撤销页要求原因并使用二次确认。
- **单个授权已实现（本地分支，待部署验收）**：`/ops`新增独立“单个授权”页签。超级管理员一次填写且只能填写一个邮箱或手机号，并选择一门或多门已发布课程；默认永久有效，也可为全部课程设置同一到期日。已验证身份直接创建`admin`来源授权，未注册身份创建180天待认领授权。
- 单个授权沿用既有`CourseGrant`与`PendingIdentity`，不新增数据库表或迁移。浏览器为每次提交生成稳定`operation_id`；在“已有访问权限”确认前后复用该值，重复请求只返回原授权，不重复创建。
- 若已验证学员对所选课程已有网站购买、免费领取或批量开课的有效权限，服务端返回来源明细并拒绝写入，直至超级管理员明确确认；若存在有效或可认领的`admin`来源授权，则必须先精确撤销后才能重新创建。
- 单条管理员授权的撤销仅限超级管理员、必须填写原因、不弹出浏览器二次确认；只撤销对应`CourseGrant(source_type=admin)`，不会影响其他来源。普通运营员仍可查询单个授权记录，但不能创建或撤销。
- 后续拓展：订单和线索查询。

**单个授权接口契约**

- `GET /api/ops/manual-grants/?q=`：运营人员查询最多100条管理员来源授权；支持身份、课程和操作凭证模糊筛选。
- `POST /api/ops/manual-grants/`：仅超级管理员创建。JSON字段为`identity_type`（`email`或`phone`）、`identity_value`、`course_ids`（不重复的已发布课程ID数组）、`operation_id`、可选`valid_until`、`confirm_existing_access`。若需要确认，返回`409`和`EXISTING_ACCESS_CONFIRMATION_REQUIRED`及来源明细；若已有有效管理员授权，返回`409`和`EFFECTIVE_MANUAL_GRANT_EXISTS`。
- `POST /api/ops/manual-grants/{grant_id}/revoke/`：仅超级管理员撤销指定管理员来源授权；字段为必填`reason`。非管理员来源记录不得通过此接口撤销。
- 退款审核与原路退款。
- 简化发票。
- 超级管理员和普通运营员权限。
- 高风险操作审计。

**不在本期实现**

- 课程编辑、上架、视频上传、支付/退款、线索、发票、企业组织、部门、席位和企业管理员。
- 短信/邮件实际发送、失败重试、单个学员撤销和按行重试；这些能力需要通知与审计模块一并落地。

**退出条件**

- 普通运营员无法执行退款、批次撤销或支付配置。
- 企业线索可以从提交进入后台跟进。
- 高风险操作有完整审计证据。

### 阶段H：第一版完善与上线准备

- Google登录。
- 设备上限与自助移除。
- 经营看板。
- 事务通知完善。
- 搜索引擎元数据。
- 性能、可访问性和兼容性检查。
- 备份与恢复演练。
- 支付对账。
- 合规与上线资料关闭。

## 6. 前端开发范围

### 6.1 页面

- 首页。
- 课程列表和搜索。
- 课程详情。
- 企业培训。
- 联系客服。
- 登录、注册、验证和找回密码。
- 订单确认和支付结果。
- 我的课程和课程目录。
- 视频播放器。
- 我的订单和发票。
- 账号安全和设备管理。
- 运营后台各模块。

### 6.2 共享交互

- 导航和响应式菜单。
- 表单验证和服务端错误展示。
- 加载、空数据、无权限和外部服务故障状态。
- 确认对话框和高风险影响预览。
- Toast或页面级操作结果。
- 表格、筛选、分页和CSV导出。

### 6.3 前端限制

- 不信任前端支付结果。
- 不在localStorage保存长期认证和播放凭证。
- 不在前端计算最终课程权限。
- 不把永久视频地址写入HTML或日志。
- 业务状态由后端返回，前端只负责展示。

## 7. 后端开发范围

### 7.1 核心模块

- identity：用户、身份、会话和设备。
- catalog：课程、章节、课时和公开目录。
- commerce：订单、支付和退款。
- entitlements：授权账本和有效权限。
- grant_batches：批量开课和待认领。
- learning：播放凭证、观看进度和实践计划。
- enterprise_leads：企业线索和跟进。
- invoices：简化发票。
- notifications：短信、邮件和持久重试。
- audit：高风险操作和状态变更。

### 7.2 后端关键要求

- 数据库唯一约束与业务幂等同时存在。
- 外部网络调用不占用长数据库事务。
- 重要异步操作先写入MySQL持久任务，再由Worker执行。
- 状态转换只能通过模块接口完成。
- 管理员权限按动作控制。
- 数据导出、退款、撤销和账号纠错必须审计。

## 8. 数据库实施

### 8.1 迁移原则

- 每次结构变更通过Django migration。
- 迁移支持空库创建和已有数据升级。
- 高风险迁移先备份并提供回滚或前向修复方案。
- 不在迁移中依赖不可控的外部服务。

### 8.2 详细设计的适用范围与约定

本节是第一版的数据库详细设计，作为后续Django migration、接口契约和验收的共同依据。表分为两种状态：

- **已实现**：已经存在于当前代码库的Django model与迁移中，是阶段C的实际数据库结构。
- **待实现**：已确认的目标结构，按阶段D至H创建；它们不是当前数据库中已经存在的表。

除非表中另有说明，采用以下统一约定：

| 项目 | 设计 |
|---|---|
| 主键 | `BIGINT` 自增主键（Django `BigAutoField`） |
| 外键 | 业务事实表优先 `PROTECT`，避免删除用户、课程或订单时丢失授权、交易和审计证据；身份验证等临时数据可 `CASCADE` |
| 时间 | MySQL以UTC保存，接口按用户时区展示；业务时间字段使用 `DATETIME`，所有重要事实保留创建时间 |
| 金额 | 人民币金额统一使用整数分字段，如 `amount_fen`；不使用浮点数 |
| 状态 | 使用受控枚举值；重要状态只允许由领域服务转换，不允许前端直接写入 |
| 身份匹配 | 邮箱去首尾空格并转小写；中国大陆手机号标准化为 `+86` 开头；匹配使用标准化值，展示使用用户资料值 |
| 幂等 | 外部回调、支付发起、批量开课和授权写入均有唯一幂等键；数据库唯一约束与业务层幂等同时存在 |
| 删除与保留 | 订单、支付、退款、授权、导入、线索跟进与审计不做普通硬删除；采用状态撤销、失效或脱敏。用户注销另行走受控匿名化流程 |
| 敏感数据 | 手机号、邮箱、企业联系人和回调原文按最小权限访问、页面脱敏、日志不完整输出；密钥、验证码明文、支付签名和永久视频地址不得入库 |

### 8.3 已实现表（截至阶段F与阶段G首期）

下表以当前Django model为准。未特别说明的 `id` 均为主键。

#### 8.3.1 身份与验证

| 表（Model） | 字段 | 约束、索引与用途 |
|---|---|---|
| `accounts_user`（`User`） | `username`、`password`、`email`、`display_name`、`phone`、`is_active`、`is_staff`、`is_superuser`、`last_login`、`date_joined` | `email` 唯一；`phone` 唯一但允许空；`display_name` 最大30字符。邮箱是当前正式登录标识，`username` 保留为Django内部兼容字段，不能作为对外昵称。 |
| `accounts_accountidentity`（`AccountIdentity`） | `user_id`、`identity_type`（`email`/`phone`/`google`）、`normalized_value`、`verified_at`、`is_primary`、`created_at` | 唯一约束：`(identity_type, normalized_value)`；一个用户可绑定多个已验证身份。 |
| `accounts_identityverificationchallenge`（`IdentityVerificationChallenge`） | `user_id`、`identity_type`、`normalized_value`、`code_hash`、`expires_at`、`attempts`、`used_at`、`created_at` | 验证码仅存哈希；到期或已使用后不得再次通过。其关联用户删除时可级联删除。 |

#### 8.3.2 课程目录

| 表（Model） | 字段 | 约束、索引与用途 |
|---|---|---|
| `catalog_course`（`Course`） | `title`、`slug`、`summary`、`price_fen`、`is_free`、`is_published`、`access_days`、`estimated_duration_minutes` | `slug` 唯一；`price_fen` 为分；`access_days` 为空表示永久有效，非空表示从授权生效日开始计算有效期。 |
| `catalog_lesson`（`Lesson`） | `course_id`、`title`、`order`、`duration_seconds`、`is_preview`、`is_published`、`video_provider_id` | 唯一约束：`(course_id, order)`；默认按 `order` 排序。`video_provider_id` 只保存视频供应商资源标识，不保存可直接公开播放的地址。 |
| `catalog_enrollment`（`Enrollment`，历史兼容） | `user_id`、`course_id`、`source`、`valid_until`、`revoked_at`、`batch_key`、`created_at` | 索引：`(user_id, course_id, revoked_at)`。该表仅为旧数据兼容保留；新授权的唯一事实源是 `entitlements_coursegrant`，不再以该表判断当前课程权益。 |

#### 8.3.3 课程授权与待认领

| 表（Model） | 字段 | 约束、索引与用途 |
|---|---|---|
| `entitlements_pendingidentity`（`PendingIdentity`） | `identity_type`（`email`/`phone`）、`normalized_value`、`expires_at`、`claimed_by_id`、`claimed_at`、`created_at` | 索引：`(identity_type, normalized_value, claimed_at)`。供未注册的线下学员在完成相同身份验证后认领；当前业务默认认领窗口为180天。 |
| `entitlements_coursegrant`（`CourseGrant`） | `user_id`、`course_id`、`pending_identity_id`、`source_type`（`website`/`free`/`live_batch`/`admin`）、`source_reference`、`idempotency_key`、`claim_window_seconds`、`status`、`valid_from`、`valid_until`、`claimed_at`、`revoked_at`、`revoked_reason`、`operator_id`、`created_at` | `idempotency_key` 唯一；索引：`(user_id, course_id, status)`、`(pending_identity_id, status)`；检查约束确保授权恰好关联一个持有者：有效授权必须关联用户，待认领授权必须关联待认领身份。一个用户拥有课程的条件是至少一条未撤销、未过期的有效授权。单个授权复用`admin`来源，`source_reference`保存操作者与稳定操作编号；每个身份—课程只能同时存在一条有效（或仍可认领）的管理员授权，必须精确撤销后才允许重新创建。 |

#### 8.3.4 免费领取订单

| 表（Model） | 字段 | 约束、索引与用途 |
|---|---|---|
| `commerce_order`（`Order`） | `order_no`、`user_id`、`course_id`、`order_type`、`currency`、`amount_fen`、`status`、`idempotency_key`、`expires_at`、`paid_at`、`closed_at`、`created_at`、`updated_at` | `order_no`、`idempotency_key` 唯一；索引：`(user_id, status, created_at)`、`(course_id, status)`；检查约束禁止负金额，并确保`free`订单金额为0。当前仅启用免费领取：已验证用户领取已发布免费课程时创建`free`、0元、`paid`状态订单，并在同一事务中创建免费来源授权。付费订单、支付尝试、回调和退款尚未实现。 |

#### 8.3.5 批量开课与运营首期（阶段F/G）

| 表（Model） | 字段 | 约束、索引与用途 |
|---|---|---|
| `grant_batches_grantbatch`（`GrantBatch`） | `batch_no`、`name`、`status`、`idempotency_key`、`source_filename`、`source_digest`、`valid_from`、`valid_until`、`claim_window_seconds`、`total_rows`、`valid_rows`、`invalid_rows`、`conflict_rows`、`duplicate_rows`、`granted_count`、`pending_claim_count`、`created_by_id`、`executed_by_id`、`executed_at`、`revoked_by_id`、`revoked_at`、`revoke_reason`、`created_at`、`updated_at` | `batch_no`、`idempotency_key`唯一；索引：`(status, created_at)`。状态为`previewed`、`executing`、`completed`、`partially_failed`、`revoked`。只保存文件名和SHA-256摘要，不保存原始Excel二进制或外部文件引用。 |
| `grant_batches_grantbatchcourse`（`GrantBatchCourse`） | `batch_id`、`course_id`、`created_at` | 唯一：`(batch_id, course_id)`；表达整批统一的课程集合。 |
| `grant_batches_grantbatchrow`（`GrantBatchRow`） | `batch_id`、`row_number`、`display_name`、`phone_normalized`、`email_normalized`、`matched_user_id`、`status`、`error_code`、`error_message`、`notification_status`、`created_at`、`updated_at` | 唯一：`(batch_id, row_number)`；索引：`(batch_id, status)`。状态为`ready`、`invalid`、`conflict`、`duplicate`、`granted`、`pending_claim`、`failed`、`revoked`。`notification_status`当前只使用`not_required`与`pending`，不会代表实际已发送。 |
| `grant_batches_grantbatchgrant`（`GrantBatchGrant`） | `batch_row_id`、`course_id`、`identity_type`、`course_grant_id`、`created_at` | 唯一：`(batch_row_id, course_id, identity_type)`。`identity_type`保留了同一未注册行同时填写手机和邮箱时产生两条待认领授权的可追溯关系。批次撤销以这些关联为唯一目标集。 |

#### 8.3.6 学习进度

| 表（Model） | 字段 | 约束、索引与用途 |
|---|---|---|
| `learning_lessonprogress`（`LessonProgress`） | `user_id`、`lesson_id`、`watched_seconds`、`last_position_seconds`、`watched_ranges`、`completion_ratio`、`completed_at`、`updated_at` | 唯一约束：`(user_id, lesson_id)`。`watched_ranges`保存服务端合并后的非重叠`[start,end)`秒区间；仅以去重覆盖率达到90%标记完成，`last_position_seconds`用于断点续播。 |

#### 8.3.7 视频资产、字幕与个人实践（阶段E）

| 表（Model） | 字段 | 约束、索引与用途 |
|---|---|---|
| `learning_videoasset`（`VideoAsset`） | `lesson_id`、`provider`、`provider_media_id`、`transcode_status`、`duration_seconds`、`published_at`、`created_at`、`updated_at` | `lesson_id`一对一；`(provider, provider_media_id)`唯一。只保存受控供应商资源标识和转码状态，绝不保存可公开复用的播放地址。 |
| `learning_subtitletrack`（`SubtitleTrack`） | `lesson_id`、`language`、`format`（`srt`/`vtt`）、`asset_ref`、`status`、`created_at`、`updated_at` | 唯一：`(lesson_id, language, format)`。仅当播放适配器同时签发对应短时字幕地址时，接口才返回字幕。 |
| `learning_practiceplan`（`PracticePlan`） | `user_id`、`lesson_id`、`goal`、`created_at`、`updated_at` | 唯一：`(user_id, lesson_id)`；`goal`最多200个纯文本字符，不支持富文本、附件、共享或教师批改。 |
| `learning_practiceitem`（`PracticeItem`） | `practice_plan_id`、`content`、`sort_order`、`completed_at`、`created_at`、`updated_at` | 唯一：`(practice_plan_id, sort_order)`；`content`最多280个字符，每份清单最多20项，仅对创建者可见。 |

当前已实现的关系如下：用户可拥有多个身份、订单、授权、进度和实践计划；课程可拥有多个课时、订单和授权；课时可关联一项视频资产和多条字幕轨道；一个免费订单通过稳定幂等键对应一条免费来源授权；一个批次拥有统一课程集合和多条批次行，每条执行产生的授权均由`GrantBatchGrant`精确关联；一个单个授权操作可为同一身份创建多条独立的`admin`来源`CourseGrant`；课时与用户组合只有一条进度记录和一份实践计划。订单、课程授权和批量开课证据采用 `PROTECT`，防止交易与权益账本被级联删除。

### 8.4 待实现表（目标结构与分阶段落位）

除已在8.3.4落地的 `commerce_order` 外，以下表尚未创建；实施时必须先提交对应migration与测试。表名是推荐的Django应用前缀命名；若实现时发生字段调整，须同步更新本节、架构文档和接口契约。

#### 8.4.1 课程目录扩展（后续迭代）

| 表 | 关键字段 | 关键约束与说明 |
|---|---|---|
| `catalog_category` | `name`、`slug`、`sort_order`、`status` | `slug` 唯一；第一版仅支持一级分类。 |
| `catalog_chapter` | `course_id`、`title`、`sort_order`、`is_published` | 唯一：`(course_id, sort_order)`；用于把当前直接归属课程的课时扩展为章节目录。 |

#### 8.4.2 订单、支付与退款（阶段D）

第一版是“一门课程一笔订单”，不建设购物车、多课程订单或优惠券拆分。免费领取也创建金额为0的订单，使购买、免费获取和后续授权拥有统一可追溯链路。

当前已实现 `commerce_order` 的免费领取部分：已验证用户可直接领取已发布免费课程，重复领取返回原订单与授权，已撤销或过期的免费来源不自动恢复。真实付费订单、支付适配、支付回调、退款及对账均按用户决定留到最后阶段处理。

| 表 | 关键字段 | 关键约束、索引与状态 |
|---|---|---|
| `commerce_order` | `order_no`、`user_id`、`course_id`、`order_type`（`paid`/`free`）、`currency`、`amount_fen`、`status`、`idempotency_key`、`expires_at`、`paid_at`、`closed_at`、`created_at`、`updated_at` | `order_no`、`idempotency_key` 唯一；索引：`(user_id, status, created_at)`、`(course_id, status)`；状态为 `created`、`pending_payment`、`paid`、`closed`、`cancelled`、`refund_pending`、`refunded`。免费订单须为`amount_fen=0`且直接进入`paid`，付费订单金额必须等于课程下单快照。 |
| `commerce_paymentattempt` | `order_id`、`channel`（`wechat`/`alipay`）、`merchant_request_no`、`channel_trade_no`、`amount_fen`、`status`、`provider_payload_ref`、`created_at`、`updated_at` | `merchant_request_no` 唯一；`(channel, channel_trade_no)` 唯一（渠道流水号存在后）；索引：`(order_id, status)`。状态为 `created`、`pending`、`succeeded`、`failed`、`cancelled`。 |
| `commerce_paymentevent` | `channel`、`event_id`、`event_type`、`payload_digest`、`received_at`、`processed_at`、`process_status`、`payment_attempt_id` | 唯一：`(channel, event_id)`；保存验签后处理结果，允许同一渠道回调安全重放。原始报文使用受控加密存储引用或脱敏摘要，不直接作为普通日志字段。 |
| `commerce_refund` | `refund_no`、`order_id`、`payment_attempt_id`、`amount_fen`、`reason`、`status`、`channel_refund_no`、`requested_by_id`、`approved_by_id`、`requested_at`、`approved_at`、`succeeded_at`、`failed_reason` | `refund_no` 唯一；渠道退款单号在同一渠道内唯一；索引：`(order_id, status)`。状态为 `requested`、`approved`、`rejected`、`processing`、`succeeded`、`failed`。仅在渠道退款成功后撤销相应支付来源的 `CourseGrant`。 |

订单支付成功与创建 `CourseGrant(source_type=website)` 必须在同一事务或可恢复的持久补偿链路中完成；前端跳转到“支付成功”页面不能直接改变订单、支付或授权状态。

#### 8.4.3 批量开课的后续增强（阶段F后续）

批量开课的首期实体和完整字段已在8.3.5落地。后续只在不改变现有授权账本语义的前提下补充：按行失败重试、失败原因分类、通知投递事实、操作审计和受控导出。不得恢复“在Excel每一行指定不同课程”的模式；运营人员始终在导入前选择整批统一课程集合。

#### 8.4.4 企业获客、发票、设备与运营支撑（阶段G至H）

| 表 | 关键字段 | 关键约束与说明 |
|---|---|---|
| `enterprise_leads_enterpriselead` | `company`、`contact_name`、`phone_normalized`、`email_normalized`、`role`、`team_size`、`scene`、`source`、`privacy_consent_at`、`status`、`owner_id`、`next_follow_up_at`、`created_at`、`updated_at` | 索引：`(status, owner_id, next_follow_up_at)`；状态为 `new`、`contacting`、`following_up`、`won`、`closed`。保留提交来源和隐私同意时间。 |
| `enterprise_leads_leadfollowup` | `lead_id`、`note`、`next_follow_up_at`、`created_by_id`、`created_at` | 索引：`(lead_id, created_at)`；跟进记录追加式保存，不直接覆盖历史内容。 |
| `invoices_invoicerequest` | `order_id`、`invoice_type`、`title`、`tax_no`、`email`、`status`、`requested_at`、`reviewed_by_id`、`issued_at`、`rejected_reason` | 一笔已支付订单第一版仅允许一条有效发票申请；状态为 `requested`、`approved`、`rejected`、`issued`、`sent`。 |
| `identity_device` | `user_id`、`device_token_hash`、`device_label`、`last_seen_at`、`revoked_at`、`created_at` | 唯一：`(user_id, device_token_hash)`；索引：`(user_id, revoked_at, last_seen_at)`。每用户最多2台未撤销设备；用户短信验证后可移除旧设备，管理员可重置全部设备。 |
| `notifications_notificationdelivery` | `channel`、`recipient_ref`、`template_code`、`business_type`、`business_id`、`status`、`attempts`、`next_retry_at`、`sent_at`、`last_error` | 唯一：`(channel, template_code, business_type, business_id)`；只用于必要事务通知，内容由模板和受控参数生成。 |
| `audit_auditlog` | `actor_id`、`action`、`object_type`、`object_id`、`request_id`、`before_data`、`after_data`、`ip_hash`、`created_at` | 索引：`(object_type, object_id, created_at)`、`(actor_id, created_at)`；用于退款、批次撤销、授权纠错、导出和设备重置等高风险动作。敏感字段需脱敏。 |
| `operations_durabletask` | `task_type`、`dedupe_key`、`payload_ref`、`status`、`attempts`、`retry_at`、`processed_at`、`last_error`、`created_at`、`updated_at` | `dedupe_key` 唯一；状态为 `pending`、`processing`、`succeeded`、`failed`。作为支付授权补偿、通知、对账和失败重试的MySQL持久任务，不以Redis作为事实源。 |

### 8.5 关键关系、完整性与访问规则

1. `User → AccountIdentity` 为一对多；`(identity_type, normalized_value)` 在全局唯一，身份冲突必须转人工，不自动合并用户。
2. `Course → Lesson` 为一对多；同一课程内课时序号唯一。第一版可直接以课程—课时组织，增加章节后由 `Chapter` 承接目录层级。
3. `User/ PendingIdentity → CourseGrant ← Course` 是权益事实核心。一条授权只关联用户或待认领身份之一，且各来源独立存在；撤销只能作用于指定来源记录。单个授权在创建前需确认现有非管理员有效来源，并禁止同一身份—课程存在两条有效或可认领的管理员来源授权。
4. `Order → PaymentAttempt → PaymentEvent` 记录交易事实；支付回调由`(channel, event_id)`去重，订单状态只能在验签、金额和商户校验全部通过后变化。
5. `Order → Refund` 记录客服申请、管理员审核和渠道结果；退款成功后按来源精确撤权，若仍存在其他有效授权，课程访问继续有效。
6. `GrantBatch → GrantBatchRow → GrantBatchGrant → CourseGrant` 支持预览、局部失败重试和按批次撤销；同一导入文件重复提交由批次幂等键拦截。
7. `User → LessonProgress ← Lesson` 为一对一进度；每次进度写入先校验课程有效授权，试看课时按公开策略另行处理。
8. 所有跨模块外键、业务幂等键和状态更新必须在MySQL事务中完成。外部支付、短信、邮件和视频供应商调用不得占用长事务；调用后的重试通过 `DurableTask` 驱动。

### 8.6 索引、迁移与验收要求

- 所有外键字段默认建立索引；查询量高的列表按实际筛选条件补充组合索引，禁止仅凭猜测建立大量冗余索引。
- 支付回调、课程有效授权、待认领查找、订单列表、批次结果、单个授权记录和线索待跟进列表是首批必须使用 `EXPLAIN` 复核的查询。
- 增加非空字段时先采用“可空/默认值 → 回填 → 约束收紧”的前向迁移；大表变更在备份副本验证后执行。
- 每个新表至少覆盖：唯一约束、非法状态转换、并发幂等、权限边界和外键保护测试；支付、授权、批量撤销额外覆盖故障补偿。
- 发布前必须在空MySQL 8数据库和含阶段C数据的升级数据库各执行一次全量迁移；验证迁移可读、初始化可重复、备份可恢复。

### 8.7 数据初始化

初始化数据包括：

- 管理员角色和权限。
- 第一版课程分类。
- 首发课程及8节目录。
- 事务通知模板。
- 企业线索状态。
- 平台占位品牌配置。

初始化数据不得包含生产密钥、真实学员或企业联系人。

## 9. 外部服务接入

每个外部系统使用独立适配器，核心模块只依赖内部接口。

| 外部系统 | 适配器能力 | 验证重点 |
|---|---|---|
| 微信支付 | 下单、回调、查询、退款、对账 | 验签、金额、幂等 |
| 支付宝 | 下单、回调、查询、退款、对账 | 验签、金额、幂等 |
| 腾讯云点播 | 上传凭证、状态、播放签名 | 权限、短时签名、超时 |
| 短信 | 验证码、事务通知 | 限流、重试、脱敏 |
| 邮件 | 验证、重置、事务通知 | 链接有效期、重试 |
| Google | OAuth和身份绑定 | 邮箱冲突、不可用降级 |

开发、测试和生产使用不同配置。所有密钥通过环境或密钥管理服务注入。

## 10. 测试实施

### 10.1 自动化测试

- 模块测试：身份、支付、授权、批量开课、单个授权、进度。
- 数据库集成测试：事务、唯一约束、并发和锁。
- 适配器契约测试：外部SDK和回调格式。
- 接口测试：权限、状态和错误码。
- 端到端测试：注册、购买、播放、批量开课、单个授权、退款和咨询。

### 10.2 手工测试

- 微信内置浏览器。
- 微信和支付宝真实沙箱或受控测试。
- 腾讯云真实测试视频。
- 手机、平板和桌面响应式。
- 管理员误操作和恢复流程。
- 备份读取和恢复演练。

### 10.3 测试数据

- 使用专用测试手机号、邮箱、商户和视频。
- 不复制生产学员名单到测试环境。
- 导入测试文件使用合成身份数据。
- 测试日志不得保留验证码、密钥和完整令牌。

## 11. 安全与合规实施

- HTTPS和安全Cookie。
- CSRF、XSS、SQL注入和上传文件防护。
- 验证码、登录、咨询和支付接口限流。
- 后台多角色最小权限。
- 敏感字段脱敏和导出审计。
- 支付、退款和课程授权对账。
- 课程版权、用户协议、隐私政策和退款规则上线闸门。
- ICP、培训、视听和支付主体要求在上线前专项核验。

## 12. 发布与回滚

### 12.1 环境

- 本地开发。
- 集成测试。
- 预发布。
- 生产。

环境之间隔离数据库、Redis、支付商户、腾讯云视频和通知账号。

### 12.2 发布前检查

- 数据迁移在备份副本验证。
- P0自动化和端到端测试通过。
- 支付、授权和批量开课测试通过。
- 配置和密钥检查通过。
- 监控、告警和备份检查通过。
- 未关闭的高严重度问题为0。

### 12.3 回滚

- 应用版本可以回滚到上一稳定版本。
- 数据迁移优先采用向前兼容和前向修复。
- 支付和授权事实不得通过回滚删除。
- 外部回调在回滚期间继续安全保存并可重放。

## 13. 研发交付物

- 前端和后端源代码。
- 数据库迁移和初始化数据。
- 接口契约。
- 自动化测试。
- 环境配置模板，不含密钥。
- 部署配置。
- 运维与恢复说明。
- 安全和合规检查记录。
- 正式系统验收报告。

## 14. 当前待定项

- 正式品牌、Logo和讲师资料。
- 每节课程视频时长、时间点和课件链接。
- 生产云平台与域名。
- 短信和邮件供应商。
- 支付商户产品和证书。
- 腾讯云转码模板。
- 数据保存期限。
- 退款审核标准与处理时效。
- 目标容量、恢复点目标和恢复时间目标。

待定项应在对应阶段进入前关闭，不允许通过开发人员自行猜测形成隐性业务规则。
