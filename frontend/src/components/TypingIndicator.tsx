import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";

const TypingIndicator = () => {
  return (
    <div className="flex gap-3 p-4">
      <Avatar className="w-8 h-8 mt-1">
        <AvatarImage src="/lovable-uploads/1efe1a23-64ce-4881-ba53-45260d5ee11d.png" alt="Miraflores Bot" />
        <AvatarFallback className="bg-primary text-primary-foreground text-xs">MB</AvatarFallback>
      </Avatar>
      
      <div className="bg-chat-bot-bg text-chat-bot-fg rounded-2xl px-4 py-3">
        <div className="flex gap-1">
          <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce"></div>
          <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
          <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
        </div>
      </div>
    </div>
  );
};

export default TypingIndicator;