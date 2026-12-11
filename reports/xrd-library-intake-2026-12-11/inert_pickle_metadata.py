"""Data-only pickle symbolic parser. Never imports/resolves/calls pickle globals.

For metadata qualification only. REDUCE/NEWOBJ/BUILD become passive records;
numeric float scalars are hidden. Numeric byte buffers are inspected separately
only after a named Pandas metadata column is identified. This is not an unpickler.
"""
import pickletools


class Symbol:
    def __init__(self,kind,fn=None,args=None,state=None):
        self.kind=kind;self.fn=fn;self.args=args;self.state=state


def parse(blob):
    if len(blob)>2_000_000:raise ValueError('Metadata pickle cap exceeded')
    stack=[];memo={};nodes=[];marker=object();operations=0
    def marked():
        index=len(stack)-1
        while index>=0 and stack[index] is not marker:index-=1
        if index<0:raise ValueError('Missing symbolic marker')
        result=stack[index+1:];del stack[index:];return result
    def node(kind,fn=None,args=None,state=None):
        value=Symbol(kind,fn,args,state);nodes.append(value);return value
    for op,arg,_ in pickletools.genops(blob):
        operations+=1
        if operations>250_000:raise ValueError('Metadata opcode cap exceeded')
        name=op.name
        if name in ('PROTO','FRAME'):continue
        if name=='MARK':stack.append(marker)
        elif name=='STOP':
            if len(stack)!=1:raise ValueError('Invalid symbolic stop')
            return stack[0],nodes
        elif name=='POP':stack.pop()
        elif name=='POP_MARK':marked()
        elif name=='DUP':stack.append(stack[-1])
        elif name=='NONE':stack.append(None)
        elif name=='NEWTRUE':stack.append(True)
        elif name=='NEWFALSE':stack.append(False)
        elif name in ('INT','BININT','BININT1','BININT2','LONG','LONG1','LONG4'):stack.append(arg)
        elif name in ('FLOAT','BINFLOAT'):stack.append(node('hidden_float'))
        elif name in ('UNICODE','BINUNICODE','SHORT_BINUNICODE','BINUNICODE8','STRING','BINSTRING','SHORT_BINSTRING'):stack.append(arg)
        elif name in ('BINBYTES','SHORT_BINBYTES','BINBYTES8','BYTEARRAY8'):stack.append(bytes(arg))
        elif name=='EMPTY_TUPLE':stack.append(())
        elif name=='EMPTY_LIST':stack.append([])
        elif name=='EMPTY_DICT':stack.append({})
        elif name=='EMPTY_SET':stack.append(node('set',args=[]))
        elif name=='TUPLE':stack.append(tuple(marked()))
        elif name.startswith('TUPLE') and name[-1] in '123':
            count=int(name[-1]);items=stack[-count:];del stack[-count:];stack.append(tuple(items))
        elif name=='LIST':stack.append(marked())
        elif name=='DICT':
            items=marked();stack.append(dict(zip(items[::2],items[1::2])))
        elif name=='APPEND':
            item=stack.pop();stack[-1].append(item)
        elif name=='APPENDS':
            items=marked();stack[-1].extend(items)
        elif name=='SETITEM':
            value=stack.pop();key=stack.pop();stack[-1][key]=value
        elif name=='SETITEMS':
            items=marked();stack[-1].update(zip(items[::2],items[1::2]))
        elif name=='ADDITEMS':
            items=marked();stack[-1].args.extend(items)
        elif name=='FROZENSET':stack.append(node('frozenset',args=marked()))
        elif name in ('PUT','BINPUT','LONG_BINPUT'):memo[int(arg)]=stack[-1]
        elif name=='MEMOIZE':memo[len(memo)]=stack[-1]
        elif name in ('GET','BINGET','LONG_BINGET'):stack.append(memo[int(arg)])
        elif name=='GLOBAL':stack.append(node('global',fn=tuple(arg.split(' ',1))))
        elif name=='STACK_GLOBAL':
            symbol=stack.pop();module=stack.pop()
            if not isinstance(module,str) or not isinstance(symbol,str):raise ValueError('Invalid global names')
            stack.append(node('global',fn=(module,symbol)))
        elif name=='REDUCE':
            args=stack.pop();fn=stack.pop();stack.append(node('reduce',fn=fn,args=args))
        elif name=='NEWOBJ':
            args=stack.pop();fn=stack.pop();stack.append(node('newobj',fn=fn,args=args))
        elif name=='NEWOBJ_EX':
            kwargs=stack.pop();args=stack.pop();fn=stack.pop();stack.append(node('newobj_ex',fn=fn,args=(args,kwargs)))
        elif name=='BUILD':
            state=stack.pop();obj=stack[-1]
            if not isinstance(obj,Symbol):raise ValueError('State on non-passive object')
            obj.state=state
        else:raise ValueError('Unsupported opcode, no execution attempted: '+name)
    raise ValueError('No symbolic stop')


def function_name(value):
    if isinstance(value,Symbol) and value.kind=='global':return value.fn
    if isinstance(value,Symbol) and isinstance(value.fn,Symbol):return function_name(value.fn)
    return None
