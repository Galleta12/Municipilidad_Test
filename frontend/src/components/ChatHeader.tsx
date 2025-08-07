import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";

const ChatHeader = () => {
  return (
    <div className="border-b bg-card px-6 py-4">
      <div className="flex items-center gap-3 max-w-4xl mx-auto">
        <Avatar className="w-10 h-10">
          <AvatarImage src="/lovable-uploads/1efe1a23-64ce-4881-ba53-45260d5ee11d.png" alt="Miraflores" />
          <AvatarFallback className="bg-primary text-primary-foreground">MF</AvatarFallback>
        </Avatar>
        <div>
          <h1 className="text-lg font-semibold text-foreground">Asistente Municipal Miraflores</h1>
          <p className="text-sm text-muted-foreground">Tu ayuda para trámites municipales</p>
        </div>
      </div>
    </div>
  );
};

export default ChatHeader;