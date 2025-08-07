import { useState } from "react";

export interface Message {
  id: string;
  content: string;
  isUser: boolean;
  timestamp: Date;
}

// API endpoint para el chatbot de Miraflores
const API_ENDPOINT = 'http://localhost:8000/api/v1/chat';

const getBotResponse = async (userMessage: string): Promise<string> => {
  try {
    const response = await fetch(API_ENDPOINT, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message: userMessage,
        timestamp: new Date().toISOString(),
      }),
    });

    if (!response.ok) {
      throw new Error(`Error de API: ${response.status}`);
    }

    const data = await response.json();
    return data.response || data.message || "Lo siento, no pude procesar tu consulta en este momento. Por favor, intenta nuevamente.";
  } catch (error) {
    console.error('Error al conectar con la API:', error);
    
    // Fallback: respuestas locales mientras la API no esté disponible
    const lowerMessage = userMessage.toLowerCase();
    
    if (lowerMessage.includes("licencia") && lowerMessage.includes("funcionamiento")) {
      return "Para obtener la licencia de funcionamiento necesitas: 1) Solicitud dirigida al Alcalde, 2) Vigencia de poder en caso de representación, 3) Declaración jurada de observancia de condiciones de seguridad, 4) Comprobante de pago por derecho de trámite. El proceso toma aproximadamente 15 días hábiles.";
    }
    
    if (lowerMessage.includes("certificado") && lowerMessage.includes("parametros")) {
      return "El Certificado de Parámetros Urbanísticos y Edificatorios se solicita en la Gerencia de Desarrollo Urbano. Documentos necesarios: solicitud, copia de DNI, comprobante de pago y plano de ubicación. Costo: S/ 54.00 y se entrega en 7 días hábiles.";
    }
    
    if (lowerMessage.includes("serenazgo") || lowerMessage.includes("seguridad")) {
      return "El Serenazgo de Miraflores funciona las 24 horas. Puedes llamar al 617-7777 para emergencias o reportes. También tenemos cámaras de videovigilancia y patrullaje constante en todo el distrito.";
    }
    
    if (lowerMessage.includes("pago") && lowerMessage.includes("arbitrios")) {
      return "Puedes pagar tus arbitrios municipales en: 1) Banco de la Nación, 2) BCP, 3) Interbank, 4) Scotiabank, 5) En línea a través de nuestra página web, 6) En las oficinas municipales. También ofrecemos facilidades de fraccionamiento.";
    }
    
    if (lowerMessage.includes("matrimonio") || lowerMessage.includes("civil")) {
      return "Para matrimonio civil necesitas: 1) Solicitud con firmas legalizadas, 2) Copia certificada de partidas de nacimiento, 3) Certificado médico prenupcial, 4) Declaración jurada de estado civil, 5) Comprobante de pago (S/ 109.00). Se programa cita previa.";
    }
    
    if (lowerMessage.includes("defuncion") || lowerMessage.includes("fallecimiento")) {
      return "Para certificados de defunción necesitas: 1) Solicitud simple, 2) Copia de DNI del solicitante, 3) Comprobante de pago (S/ 31.00). Si eres familiar directo o tienes poder notarial. Se entrega el mismo día.";
    }
    
    if (lowerMessage.includes("horario") || lowerMessage.includes("atencion")) {
      return "Nuestros horarios de atención son: Lunes a viernes de 8:00 AM a 4:30 PM. Sábados de 8:00 AM a 12:30 PM. Para trámites en línea, puedes acceder 24/7 a través de nuestra página web oficial.";
    }
    
    if (lowerMessage.includes("ubicacion") || lowerMessage.includes("direccion")) {
      return "La Municipalidad de Miraflores está ubicada en Av. Larco 400, Miraflores. También tenemos oficinas descentralizadas en el Parque Central de Miraflores. Cerca de las estaciones del Metropolitano y fácil acceso en transporte público.";
    }
    
    return "Te ayudo con información sobre trámites municipales de Miraflores. Puedo orientarte sobre licencias, certificados, pagos, matrimonios civiles, y más. ¿En qué trámite específico necesitas ayuda? También puedes llamar al (01) 617-7777 para más información.";
  }
};

export const useChat = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "1",
      content: "¡Hola! Soy tu asistente virtual de la Municipalidad de Miraflores. Estoy aquí para ayudarte con información sobre trámites municipales. ¿En qué puedo ayudarte hoy?",
      isUser: false,
      timestamp: new Date(),
    },
  ]);
  
  const [isLoading, setIsLoading] = useState(false);

  const sendMessage = async (content: string) => {
    const userMessage: Message = {
      id: Date.now().toString(),
      content,
      isUser: true,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    // Llamar a la API
    try {
      const responseContent = await getBotResponse(content);
      const botResponse: Message = {
        id: (Date.now() + 1).toString(),
        content: responseContent,
        isUser: false,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, botResponse]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorResponse: Message = {
        id: (Date.now() + 1).toString(),
        content: "Lo siento, hubo un error al procesar tu mensaje. Por favor, intenta nuevamente.",
        isUser: false,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorResponse]);
    } finally {
      setIsLoading(false);
    }
  };

  return {
    messages,
    sendMessage,
    isLoading,
  };
};