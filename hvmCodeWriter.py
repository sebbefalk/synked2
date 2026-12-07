"""
hvmCodeWriter.py -- Code Writer class for Hack VM translator
"""

import os
from hvmCommands import *

debug = False

class CodeWriter(object):
    
    def __init__(self, outputName):
        """
        Open 'outputName' and gets ready to write it.
        """
        self.file = open(outputName, 'w')
        self.SetFileName(outputName)

        self.labelNumber = 0
        self.returnLabel = None
        self.callLabel = None
        self.cmpLabels = {}
        self.needHalt = True


    def Debug(self, value):
        """
        Set debug mode.
        Debug mode writes useful comments in the output stream.
        """
        global debug
        debug = value


    def Close(self):
        """
        Write a jmp $ and close the output file.
        """
        if self.needHalt:
            if debug:
                self.file.write('    // <halt>\n')
            label = self._UniqueLabel()
            self._WriteCode('@%s, (%s), 0;JMP' % (label, label))
        self.file.close()


    def SetFileName(self, fileName):
        """
        Sets the current file name to 'fileName'.
        Restarts the local label counter.

        Strips the path and extension.  The resulting name must be a
        legal Hack Assembler identifier.
        """
        if (debug):
            self.file.write('    // File: %s\n' % (fileName))
        self.fileName = os.path.basename(fileName)
        self.fileName = os.path.splitext(self.fileName)[0]
        self.functionName = None


    def Write(self, line):
        """
        Raw write for debug comments.
        """
        self.file.write(line + '\n')

    def _UniqueLabel(self):
        """
        Make a globally unique label.
        The label will be _sn where sn is an incrementing number.
        """
        self.labelNumber += 1
        return '_' + str(self.labelNumber)


    def _LocalLabel(self, name):
        """
        Make a function/module unique name for the label.
        If no function has been entered, the name will be
        FileName$$name. Otherwise it will be FunctionName$name.
        """
        if self.functionName != None:
            return self.functionName + '$' + name
        else:
            return self.fileName + '$$' + name


    def _StaticLabel(self, index):
        """
        Make a name for static variable 'index'.
        The name will be FileName.index
        """
        return self.fileName + '.' + str(index)    


    def _WriteCode(self, code):
        """
        Write the comma separated commands in 'code'.
        """
        code = code.replace(',', '\n').replace(' ', '')
        self.file.write(code + '\n')
        



    def WritePushPop(self, commandType, segment, index):
        """
        Write Hack code for 'commandType' (C_PUSH or C_POP).
        'segment' (string) is the segment name.
        'index' (int) is the offset in the segment.
	To be implemented as part of Project 6
	
	    For push: Pushes the content of segment[index] onto the stack. It is a good idea to move the value to be pushed into a register first, then push the content of the register to the stack.
        For pop: Pops the top of the stack into segment[index]. You may need to use a general purpose register (R13-R15) to store some temporary results.
        Hint: Recall that there are 8 memory segments in the VM model, but only 5 of these exist in the assembly definition. Also, not all 8 VM segments allow to perform both pop and push on them. Chapter 7.3 of the book explains memory segment mapping.
        Hint: Use pen and paper first. Figure out how to compute the address of segment[index] (except for constant). Then figure out how you move the value of segment[index] into a register (by preference D). Then figure out how to push a value from a register onto the stack. 
        Hint: For pop, you already know how to compute the address of segment[index]. Store it in a temporary register (you can use R13 to R15 freely). Then read the value from the top of the stack, adjust the top of the stack, and then store the value at the location stored in the temporary register.
    
    PUSH constant is implemented as an example. Other solutions are possible too.

        """
        basedictonary = {
            "local": "LCL",
            "argument": "ARG",
            "this": "THIS",
            "that": "THAT"
                }
        if commandType == C_PUSH: #We add something to the stack
      
            
            if segment in ["argument", "local", "this", "that"]:
                code = "@" + basedictonary[segment] + ","  
                code += "A=M,"
                code += "D=A,"
                code += "@" + index + "," 
                code += "A=D+A,"
                code += "D=M,"
                
            elif segment == ("constant"):
                code = "@" + index + "," 
                code += "D=A,"
                 
            elif segment == ("temp"):
                indexint = str(int(index)+5)
                code = "@" + indexint + "," 
                code += "D=M,"

                
            elif segment == ("pointer"):
                if int(index) == 0:
                    code = "@3" + "," 
                    code += "D=M,"
                elif int(index) == 1:
                    code = "@4" + "," 
                    code += "D=M,"

                    
            elif segment == ("static"):
                code = "@" + self.fileName + "." + index + ","
                code += "D=M,"

                
            code += "@SP,"
            code += "A=M,"
            code += "M=D,"
            code += "@SP,"
            code += "M=M+1"
            self._WriteCode(code)
            
        if commandType == C_POP:
            if segment in ["argument", "local", "this", "that"]:
                code = "@SP,"
                code += "M=M-1,"
                code += "A=M,"
                code += "D=M," #Lägger toppen av stacken i datan SP-1 i datan
                code += "@R13,"
                code += "M=D," #Sparar toppen av stacken i R13
                code += "@" + basedictonary[segment] + "," 
                code += "D=M,"
                code += "@" + index + (",")
                code += "D=D+A,"
                code += "@R14,"
                code += "M=D,"
                code += "@R13,"
                code += "D=M,"
                code += "@R14,"
                code += "A=M,"
                code += "M=D,"
            
            if segment == "static":
                code = "@SP,"
                code += "AM=M-1,"
                code += "D=M,"
                code += "@" + self.fileName + "." + index + ","
                code += "M=D,"

            if segment == "temp":
                indexint2 = str(int(index)+5)
                code = "@SP,"
                code += "AM=M-1,"
                code += "D=M,"
                code += "@" + indexint2 + ","
                code += "M=D,"
                
            if segment == "pointer":
                code = "@SP,"
                code += "AM=M-1,"
                code += "D=M,"
                if int(index) == 0:
                    code += "@3,"
                    code += "M=D,"
                elif int(index) == 1:
                    code += "@4,"
                    code += "M=D,"
                    
            self._WriteCode(code)
           


    def WriteArithmetic(self, command):
        """
        Write Hack code for stack arithmetic 'command' (str).
    To be implemented as part of Project 6
        
        Compiles the arithmetic VM command into the corresponding ASM code. Recall that the operands (one or two, depending on the command) are on the stack and the result of the operation should be placed on the stack.
        The unary and the logical and arithmetic binary operators are simple to compile. 
         The three comparison operators (EQ, LT and GT) do not exist in the assembly language. The corresponding assembly commands are the conditional jumps JEQ, JLT and JGT. You need to implement the VM operations using these conditional jumps. You need two labels, one for the true condition and one for the false condition and you have to put the correct result on the stack.
        """
        dictonaryofthings = {
                "not":"!",
                "neg":"-",
                "add":"+",
                "sub":"-",
                "and":"&",
                "or":"|",
                "eq":"D;JEQ",
                "lt":"D;JLT",
                "gt":"D;JGT"    
                }
        
        if command in ("not", "neg"):
            code = "@SP,"
            code += "A=M-1,"
            code += "D=" + dictonaryofthings[command] + "M,"
            code += "M=D"
            self._WriteCode(code)
        
        elif command in ("add", "sub", "and", "or"):
            code = "@SP,"
            code += "A=M-1,"
            code += "D=M,"
            code += "@SP,"
            code += "M=M-1,"
            code += "A=M-1,"
            code += "D=M" + dictonaryofthings[command] +"D,"
            code += "M=D,"
            self._WriteCode(code)
 
        elif command == "eq":
            falselabel = self._UniqueLabel()
            truelabel = self._UniqueLabel()
            skiplabel = self._UniqueLabel()
            
            code = "@SP,"
            code += "A=M-1,"
            code += "D=M,"
            code += "A=A-1,"
            code += "D=M-D,"
            
            code += "@"+ truelabel + ","
            code += "" + dictonaryofthings[command] + ","
            code += "@" + falselabel + ","
            code += "0;JMP,"
            
            code += "(" + truelabel + "),"
            code += "D=D-1,"
            code += "@SP,"
            code += "M=M-1,"
            code += "A=M-1,"
            code += "M=D,"
            code += "@" + skiplabel + ","
            code += "0;JMP"
            
            code += "(" + falselabel + "),"
            code += "@R0,"
            code += "D=A,"
            code += "@SP,"
            code += "M=M-1,"
            code += "A=M-1,"
            code += "M=D,"

            code += "(" + skiplabel + "),"
            self._WriteCode(code)
        
    def WriteInit(self, sysinit = True):
        """
        Write the VM initialization code:
    To be implemented as part of Project 7
        """
        if (debug):
            self.file.write('    // Initialization code\n')


    def WriteLabel(self, label):
        code = "(" + str(label) + "),"
        self._WriteCode(code)
        
        
    def WriteGoto(self, label):
        code = "@" + str(label) + ","
        code += "0;JMP,"
        self._WriteCode(code)


    def WriteIf(self, label):
        code = "@SP,"
        code += "A=M-1,"
        code += "D=M,"
        code += "@" + str(label) + ","
        code += "D;JNE,"
        self._WriteCode(code)
        

    def WriteFunction(self, functionName, numLocals):
        loopcounter = 0
        code = "(" + functionName + "),"
        loop = True
        while True:
            if loopcounter != int(numLocals):
                code += "@SP,"
                code += "M=M+1,"
                code += "A=M-1,"
                code += "D=0,"
                code += "M=D,"
                loopcounter += 1
            else:
                loop = False
                self._WriteCode(code)
                break


    def WriteReturn(self):
        code = ""

    def WriteCall(self, functionName, numArgs):
        """
        Write Hack code for 'call' VM command.
	To be implemented as part of Project 7
        """

    
