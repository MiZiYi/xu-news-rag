import smtplib
from email.mime.text import MIMEText
from email.header import Header
from config import EMAIL_CONFIG

def send_notify_email(title, content):
    """发送邮件通知：title=邮件标题，content=邮件内容"""
    try:
        # 1. 配置邮件内容
        msg = MIMEText(content, 'plain', 'utf-8')  # 文本类型邮件
        msg['From'] = Header(EMAIL_CONFIG["sender"], 'utf-8')  # 发件人
        msg['To'] = Header(EMAIL_CONFIG["receiver"], 'utf-8')    # 收件人
        msg['Subject'] = Header(title, 'utf-8')                  # 邮件标题

        # 2. 连接邮箱服务器（QQ邮箱用smtp.qq.com，端口465）
        server = smtplib.SMTP_SSL('smtp.qq.com', 465)
        # 3. 登录邮箱（用授权码，不是密码）
        server.login(EMAIL_CONFIG["sender"], EMAIL_CONFIG["password"])
        # 4. 发送邮件
        server.sendmail(
            EMAIL_CONFIG["sender"],
            EMAIL_CONFIG["receiver"],
            msg.as_string()
        )
        # 5. 关闭连接
        server.quit()
        print("邮件发送成功！")
        return True
    except Exception as e:
        print(f"邮件发送失败：{e}")
        return False

# 测试：运行该文件，看是否能收到邮件
if __name__ == "__main__":
    send_notify_email(
        title="知识库测试通知",
        content="测试：知识库已成功入库1条数据！"
    )