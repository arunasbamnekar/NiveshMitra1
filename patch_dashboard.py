from pathlib import Path

p = Path("static/index.html")
s = p.read_text(encoding="utf-8")

pairs = {
    "${mr ? 'क्लायंट' : 'Client'}": "${dashboardText('client')}",
    "${mr ? 'प्रकार' : 'Product'}": "${dashboardText('product')}",
    "${mr ? 'रक्कम' : 'Amount'}": "${dashboardText('amount')}",
    "${mr ? 'देय तारीख' : 'Due Date'}": "${dashboardText('dueDate')}",
    "${mr ? 'स्थिती' : 'Status'}": "${dashboardText('status')}",
    "${mr ? 'अजून क्लायंट उपलब्ध नाहीत.' : 'No clients available yet.'}": "${dashboardText('noClients')}",
    "${mr ? 'एकूण' : 'Total'}": "${dashboardText('total')}",
    "${mr ? 'जलद कृती' : 'Quick Actions'}": "${dashboardText('quickActions')}",
    "${mr ? 'नमुना CSV' : 'Sample CSV'}": "${dashboardText('sampleCsv')}",
    "${mr ? 'अहवाल डाउनलोड' : 'Download Report'}": "${dashboardText('downloadReport')}",
    "${mr ? 'कंप्लायन्स रिपोर्ट' : 'Compliance Report'}": "${dashboardText('complianceReport')}",
    "${mr ? 'क्लायंट CSV' : 'Client CSV'}": "${dashboardText('clientCsv')}",
    "${mr ? 'सुरक्षित संदेश प्रक्रिया' : 'Safe Messaging'}": "${dashboardText('safeMessaging')}",
}

for old, new in pairs.items():
    if old not in s:
        print("Not found:", old)
    else:
        s = s.replace(old, new, 1)
        print("Updated:", new)

p.write_text(s, encoding="utf-8")
print("Dashboard table/actions patch finished.")