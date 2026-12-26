using System.Linq;
using Shapes;

namespace Other;

public interface ITask { void Do(); }
public class Circle : ITask {
    public void Do() {
        var list = new List<int>();
        list.Add(1);
    }
}
class Worker : ITask {
    public void Do() { }
}
