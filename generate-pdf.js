const { chromium } = require('playwright');

(async () => {
  const htmlPath = 'file:///Users/wangxiaoxian/wuyan/WorkBuddy橙皮书.html';
  const pdfPath = '/Users/wangxiaoxian/wuyan/WorkBuddy橙皮书.pdf';

  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();

  await page.goto(htmlPath, {
    waitUntil: 'networkidle',
    timeout: 60000
  });

  await page.pdf({
    path: pdfPath,
    format: 'A4',
    printBackground: true,
    displayHeaderFooter: false,
    margin: {
      top: '12mm',
      right: '12mm',
      bottom: '12mm',
      left: '12mm'
    }
  });

  await browser.close();
  console.log('PDF generated:', pdfPath);
})();
