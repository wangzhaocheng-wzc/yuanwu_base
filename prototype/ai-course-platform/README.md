# AI课程平台网页原型

> PROTOTYPE：一次性UI验证代码，不是生产实现。

## 原型问题

如何把“AI培训官网、学员视频回放中心和运营后台”组合成清晰的响应式产品，并验证三类用户入口和关键流程？

## 启动

~~~bash
python3 -m http.server 4173 \
  --bind 127.0.0.1 \
  --directory /Users/wik/Documents/guanwang/prototype/ai-course-platform
~~~

打开：

- http://127.0.0.1:4173/?variant=A&screen=home
- http://127.0.0.1:4173/?variant=B&screen=home
- http://127.0.0.1:4173/?variant=C&screen=home

## 页面

- home：首页，3种方案
- course：课程详情
- auth：登录注册
- checkout：订单确认
- learning：我的课程
- player：视频播放
- enterprise：企业培训咨询
- admin：运营后台

## 约束

- AI实战学院为占位品牌。
- 使用模拟数据，不调用支付、数据库、腾讯云、短信、邮件或Google。
- 状态只保存在当前页面内存中，刷新后重置。
- 首页底部方案切换器仅在本地环境显示。

## 设计方案

- A：企业可信型。白色官网、明确价值、课程与企业能力并重。
- B：成果叙事型。编辑式布局，以工作成果和学习路径组织内容。
- C：AI工作台型。深色科技界面，以场景入口和项目能力展示课程。

## 验收截图

- `screenshots/desktop-home-c.png`：桌面端 C 方案首页。
- `screenshots/mobile-course.png`：移动端课程详情。
- `screenshots/mobile-admin.png`：移动端运营后台。

完整结果见项目根目录的 `ACCEPTANCE-RESULT-网页原型.md`。
