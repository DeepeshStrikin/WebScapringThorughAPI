import { GoogleGenerativeAI } from "@google/generative-ai";
import fs from "fs";

// Load your Gemini API key from environment variable
const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY);

async function extractOCR() {
  try {
    const model = genAI.getGenerativeModel({ model: "gemini-1.5-pro" });

    // Read the image
    const imageData = fs.readFileSync("IMG-20250901-WA0004 (1).jpg");

    // Send request to Gemini
    const result = await model.generateContent([
      {
        inlineData: {
          mimeType: "image/jpeg",
          data: imageData.toString("base64"),
        },
      },
      {
        text: `
          Extract the following fields from this invoice image and return ONLY JSON:
          {
            "vendorName": "",
            "invoiceNumber": "",
            "purchaseDate": "",
            "purchaseDetails": "",
            "totalAmount": ""
          }
        `,
      },
    ]);

    // Get text response
    const responseText = result.response.text();

    // Try parsing JSON safely
    let extractedData;
    try {
      extractedData = JSON.parse(responseText);
    } catch (err) {
      console.error("Response was not pure JSON, showing raw output instead:");
      console.log(responseText);
      return;
    }

    // Print structured JSON
    console.log("✅ Extracted Invoice Data:");
    console.log(extractedData);

  } catch (error) {
    console.error("❌ Error during OCR extraction:", error);
  }
}

// Run the function
extractOCR();
