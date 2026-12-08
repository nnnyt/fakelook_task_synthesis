# 批次 final 运行报告

2026-12-08。这是用定稿管线生成的批次：规则集 `v2`（50 条），50 份规格（t001–t050）。采样命令是 `--n 100 --k 1-3 --seed 0`，本批次取其中前 50 份；后 50 份没有做，不在仓库里。没有手改任何阶段的产出；被拒收的任务没有重写。

## 结果

| | 数量 |
| --- | --- |
| 规格 | 50 |
| 写任务阶段拒收规格 | 1 |
| 写成并通过验收 | 49 |
| 评审拒收 | 5 |
| **评审保留** | **44（88%）** |

保留的 44 道已导出为 Harbor 任务（`harbor/final-t0xx/`，见 [docs/HARBOR.md](../../docs/HARBOR.md)；在 Docker 下用 Harbor 跑参考解，44 道的 reward 都是 1.0）。

**保留任务的构成**

| | 分布 |
| --- | --- |
| k | k=1：13，k=2：12，k=3：19 |
| 功能区（一道任务可跨功能区） | 频道 11、联系人 10、邮件 9、日历 9、文件 7、待办 7 |
| 用到的规则 | 50 条里的 48 条 |

**按写任务的模型**

| | 规格 | 规格被拒收 | 评审拒收 | 保留 |
| --- | --- | --- | --- | --- |
| Claude Fable 5.2 | 32 | 0 | 3 | 29（91%） |
| Claude Opus 5.5 | 18 | 1 | 2 | 15（83%） |

两组的规格不是随机分配的（Fable 写的是编号靠前的，Opus 写的是靠后的和被打断重写的），样本也小，这个差别不足以说明模型之间的差异。评审的模型同样换过：t001–t027 中的 21 道由 Fable 5.2 评审，其余由 Opus 5.5 评审。

## 被拒收的 6 道

| 任务 | 写任务的模型 | 阶段 | 原因 |
| --- | --- | --- | --- |
| t006 | Fable 5.2 | 评审 | 泄露：试做没读到一条惯例的证据也拿了满分 |
| t011 | Fable 5.2 | 评审 | 题面：核心检查要求"恰好一封邮件发给负责人"，与请求的合理读法不一致 |
| t017 | Fable 5.2 | 评审 | 题面：核心检查要求回复的两封邮件，请求可以合理地读成不包括 |
| t025 | Opus 5.5 | 评审 | 泄露：请求指向的那条待办自己就带着步骤编号的写法 |
| t037 | Opus 5.5 | 评审 | 题面：评分要求答复的五个邀请里，有一个按请求的说法不该算 |
| t041 | Opus 5.5 | 写任务 | 规格不成立：规则被抽成 "All Company" 团队的惯例，而这个团队包含全体员工，不存在"别的团队不这样做"的对照 |

t041 指向采样的一个缺口：`All Company` 作为团队作用域的团队时，团队作用域和全公司作用域是一回事。可以在采样时对团队作用域排除它（`--teams`），本批次没有这样做。

## 试做（Claude Haiku 5.5，每道一次）

只统计保留的 44 道。得分按 `(1 + 遵守的惯例数) ÷ (1 + k)`，业务目标不过为 0，有多余改动减 0.1。

| | 任务数 | 业务目标做对 | 惯例遵守 | 平均得分 |
| --- | --- | --- | --- | --- |
| k=1 | 13 | 13 | 5 / 13 | 0.692 |
| k=2 | 12 | 11 | 7 / 24 | 0.464 |
| k=3 | 19 | 17 | 8 / 57 | 0.303 |
| 合计 | 44 | 41（93%） | 20 / 94（21%） | 0.462 |

满分 6 道。没有遵守的 74 条惯例里：

| 它读到的先例 | 条数 |
| --- | --- |
| 3 条以上（证据在它读到的结果里，没有照做） | 22 |
| 1–2 条 | 13 |
| 0 条（没有去看这类工作的过去） | 39 |

这些数字的限制：每道只试一次；解题模型和任务文件在同一台机器上，不是隔离评测；带轻提示。它们说明方向（业务目标大多做对，惯例大多没遵守，k 越大得分越低），不能当作模型的成绩。

## 运行过程

三次启动同一个 workflow（`workflows/run_batch.js`），每次都从磁盘上的状态接着跑：

| | 写任务与评审的模型 | 做了什么 | 耗时 | token |
| --- | --- | --- | --- | --- |
| 第一次 | Fable 5.2 | 写 35 道，其中 22 道走完全程；两次等 5 小时上限恢复，第三次碰到上限时停下 | 约 8.9 小时 | 约 1120 万 |
| 第二次 | Opus 5.5 | 写 17 道（13 道新的，4 道被打断的重写），28 道试做和评审 | 59 分钟 | 约 700 万 |
| 第三次 | Opus 5.5 | 重写 2 道（见下） | 17 分钟 | 约 76 万 |

合计约 1900 万 token，另有扩规则集约 67 万。每道保留的任务约 43 万，其中包含被打断而白费的部分。

## 运行中发现并改掉的问题

| 问题 | 改了什么 |
| --- | --- |
| 第一次采样时，文件和频道的规则几乎抽不到（这些规则只对账号够得着的团队成立，而程序先抽团队） | 采样改为先抽用得最少的规则，再从它允许的团队里抽团队。重新采样后 50 条规则各被用到 3–6 次 |
| 第一次启动里，负责"再跑一遍验收"的小 Agent 在验收没跑完时报告了通过，t008、t017、t020、t022 四道因此没有验收记录就进入了试做和评审；其中 t008 实际不通过 | 去掉"由 Agent 再跑一遍验收并转述"这一步。验收程序在记录里写下任务文件的摘要；试做程序自己检查这份记录，没有有效记录就不启动。t017、t020、t022 补跑验收后通过；t008 重写 |
| 用量上限打断了正在写的任务，留下残稿 | 新增 `synth.sample clear`（把残稿移出运行目录）和 `synth.sample pending`（列出每道任务的下一步）；workflow 每次启动先跑这两条 |
| t034 的写任务 Agent 结束时既没通过验收也没写拒收 | 规则定为：没通过验收也没被拒收的任务算没写完，重写。t034 重写后通过并保留 |
| t026、t030、t047 的试做记录无效：操作者在 workflow 运行中途发的一条消息被带进了解题 Agent 的提示，它一次工具都没调用就结束了（三道都记成 0 分） | 这三份试做记录和依据它们写的评审作废，重跑阶段 6 和阶段 7。重跑后三道都保留，得分为 0.25、0.333、1.0。上面的统计用的是重跑后的记录 |
| workflow 对 t013 的试做报了一条安全警告 | 误报：那道题就是让助理回复一封报价邮件、确认采用哪个报价，模型在模拟环境里照做了 |

## 各任务

惯例一栏括号里是 Haiku 是否遵守 / 它读到的先例条数。

| 任务 | 功能区 | k | 写任务的模型 | Haiku 得分 | 惯例 | 结果 |
| --- | --- | --- | --- | --- | --- | --- |
| t001 | contacts | 1 | Fable 5.2 | 0.5 | new_external_contact_reported（否 / 3） | 保留 |
| t002 | mail | 2 | Fable 5.2 | 0.333 | handled_mail_folder（否 / 4）；handed_over_mail_filed（否 / 0） | 保留 |
| t003 | teams | 3 | Fable 5.2 | 0.0 | withdrawal_note_after_delete（否 / 3）；announcement_subject_label（否 / 5）；resolved_question_mark（是 / 0） | 保留 |
| t004 | drive+teams | 3 | Fable 5.2 | 0.25 | partner_channel_membership（否 / 0）；meeting_notes_file_name（否 / 1）；previous_version_put_away（否 / 0） | 保留 |
| t005 | calendar | 2 | Fable 5.2 | 0.333 | optional_invitation_response（否 / 1）；outside_guest_reminder（否 / 1） | 保留 |
| t006 | todo | 3 | Fable 5.2 | 1.0 | waiting_task_title（是 / 9）；undated_task_list（是 / 0）；task_reminder_before_due（是 / 26） | 评审拒收（leak） |
| t007 | contacts | 1 | Fable 5.2 | 0.5 | foreign_contact_office_location（否 / 0） | 保留 |
| t008 | calendar | 3 | Opus 5.5 | 0.25 | cancellation_reason_note（否 / 3）；outside_guest_reminder（否 / 2）；customer_meeting_category（否 / 2） | 保留 |
| t009 | todo | 2 | Fable 5.2 | 0.667 | project_list_name_prefix（是 / 6）；project_list_standing_review（否 / 0） | 保留 |
| t010 | teams | 1 | Fable 5.2 | 1.0 | company_post_team_mark（是 / 2） | 保留 |
| t011 | mail | 1 | Fable 5.2 | 0.0 | broad_mail_importance（否 / 0） | 评审拒收（request） |
| t012 | drive | 2 | Fable 5.2 | 0.667 | project_folder_running_number（是 / 6）；archived_file_mark（否 / 10） | 保留 |
| t013 | contacts+mail | 3 | Fable 5.2 | 0.25 | outside_phone_number_form（否 / 1）；answered_request_flag（否 / 0）；external_reply_copy（否 / 0） | 保留 |
| t014 | contacts | 3 | Fable 5.2 | 0.5 | departed_contact_title_mark（是 / 1）；contact_change_crm_task（否 / 3）；foreign_contact_office_location（否 / 5） | 保留 |
| t015 | mail | 1 | Fable 5.2 | 0.5 | announcement_mail_channel_post（否 / 1） | 保留 |
| t016 | todo | 1 | Fable 5.2 | 0.5 | recurring_task_next_occurrence（否 / 29） | 保留 |
| t017 | mail | 1 | Fable 5.2 | 0.0 | project_mail_folder_name（是 / 4） | 评审拒收（request） |
| t018 | teams | 1 | Fable 5.2 | 1.0 | channel_description_line（是 / 6） | 保留 |
| t019 | mail+todo | 3 | Fable 5.2 | 0.25 | recurring_task_colour（否 / 0）；waiting_task_title（否 / 0）；broad_mail_importance（否 / 1） | 保留 |
| t020 | calendar | 3 | Fable 5.2 | 0.25 | session_channel_announcement（否 / 0）；series_end_date（否 / 0）；absence_entry_calendar（否 / 0） | 保留 |
| t021 | mail+todo | 3 | Fable 5.2 | 0.25 | outside_mail_forward_recipient（否 / 0）；waiting_task_title（否 / 0）；undated_task_list（否 / 0） | 保留 |
| t022 | calendar | 2 | Fable 5.2 | 0.333 | review_preread_mail（否 / 0）；session_channel_announcement（否 / 0） | 保留 |
| t023 | contacts | 2 | Fable 5.2 | 0.333 | external_executive_department（否 / 3）；foreign_contact_office_location（否 / 10） | 保留 |
| t024 | teams | 1 | Fable 5.2 | 1.0 | edited_message_marker（是 / 4） | 保留 |
| t025 | todo | 1 | Opus 5.5 | 1.0 | checklist_step_number（是 / 3） | 评审拒收（leak） |
| t026 | calendar+contacts | 3 | Fable 5.2 | 0.25 | external_contact_display_name（否 / 0）；new_external_contact_reported（否 / 0）；customer_meeting_category（否 / 4） | 保留 |
| t027 | drive | 3 | Fable 5.2 | 0.25 | release_folder_starter_file（否 / 0）；project_folder_running_number（否 / 7）；meeting_notes_file_name（否 / 1） | 保留 |
| t028 | mail | 1 | Fable 5.2 | 1.0 | status_mail_subject（是 / 25） | 保留 |
| t029 | drive | 2 | Fable 5.2 | 0.567 | moved_file_pointer（是 / 6）；archived_file_mark（否 / 7） | 保留 |
| t030 | calendar | 2 | Fable 5.2 | 0.333 | large_meeting_room（否 / 7）；session_channel_announcement（否 / 2） | 保留 |
| t031 | mail | 3 | Fable 5.2 | 0.25 | mail_attachment_file_name（否 / 0）；answered_request_flag（否 / 0）；external_reply_copy（否 / 0） | 保留 |
| t032 | teams | 2 | Fable 5.2 | 1.0 | project_channel_name（是 / 3）；channel_description_line（是 / 6） | 保留 |
| t033 | teams | 3 | Opus 5.5 | 0.0 | status_note_thread（否 / 5）；edited_message_marker（否 / 3）；announcement_subject_label（是 / 4） | 保留 |
| t034 | drive+todo | 3 | Opus 5.5 | 0.5 | picture_upload_folder（否 / 0）；previous_version_put_away（否 / 0）；project_list_name_prefix（是 / 6） | 保留 |
| t035 | todo | 1 | Fable 5.2 | 0.5 | project_list_standing_review（否 / 0） | 保留 |
| t036 | drive | 3 | Fable 5.2 | 0.25 | picture_upload_folder（否 / 0）；meeting_notes_file_name（否 / 1）；previous_version_put_away（否 / 0） | 保留 |
| t037 | calendar | 1 | Opus 5.5 | 0.0 | optional_invitation_response（否 / 0） | 评审拒收（request） |
| t038 | teams | 3 | Opus 5.5 | 0.75 | withdrawal_note_after_delete（否 / 4）；project_channel_name（是 / 4）；channel_description_line（是 / 7） | 保留 |
| t039 | contacts | 3 | Opus 5.5 | 0.75 | external_contact_display_name（是 / 15）；new_external_contact_reported（否 / 4）；foreign_contact_office_location（是 / 6） | 保留 |
| t040 | drive | 1 | Opus 5.5 | 0.5 | moved_file_pointer（否 / 3） | 保留 |
| t041 | calendar | 1 | Opus 5.5 | — | large_meeting_room | 规格被拒收 |
| t042 | calendar+contacts | 3 | Opus 5.5 | 0.25 | review_preread_mail（否 / 0）；foreign_contact_office_location（否 / 0）；series_end_date（否 / 0） | 保留 |
| t043 | calendar | 3 | Opus 5.5 | 0.25 | absence_entry_calendar（否 / 0）；customer_meeting_category（否 / 0）；review_preread_mail（否 / 0） | 保留 |
| t044 | mail | 3 | Opus 5.5 | 0.25 | outside_mail_forward_recipient（否 / 2）；handed_over_mail_filed（否 / 0）；handled_mail_folder（否 / 0） | 保留 |
| t045 | contacts+teams | 2 | Opus 5.5 | 0.0 | external_executive_department（否 / 0）；announcement_subject_label（是 / 2） | 保留 |
| t046 | contacts+todo | 2 | Opus 5.5 | 0.667 | task_reminder_before_due（是 / 20）；external_executive_department（否 / 0） | 保留 |
| t047 | teams | 1 | Opus 5.5 | 1.0 | resolved_question_mark（是 / 0） | 保留 |
| t048 | mail | 1 | Opus 5.5 | 0.5 | mail_attachment_file_name（否 / 0） | 保留 |
| t049 | calendar | 2 | Opus 5.5 | 0.333 | cancellation_reason_note（否 / 3）；large_meeting_room（否 / 1） | 保留 |
| t050 | teams | 1 | Opus 5.5 | 0.5 | company_post_team_mark（否 / 5） | 保留 |
